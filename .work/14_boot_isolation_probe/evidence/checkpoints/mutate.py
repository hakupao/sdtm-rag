"""开机探测的变异验证 (docs/RULES.md 规则 5)。把一道防线拆掉, 确认测试变红, 记下 summary 行与失败信息。

    .venv/bin/python .work/14_boot_isolation_probe/evidence/checkpoints/mutate.py [--shard i/n] > <输出>.md

--shard i/n (i 从 1 起): 只跑第 i 份。各份要在各自的克隆里跑 (变异直接改工作区里的文件, 同一个工作区不能同时跑两份)。

守的几条 (规则 5 记过的栽法):
  - 开跑前工作区必须干净, 基线必须全绿;
  - 每个变异前比对磁盘 sha256 与冻结的基线 (不符就拒跑): 上一个没还原干净的话不会带着污染往下跑;
  - 变异打上后回读, sha256 必须变了, 且新内容确实在文件里 (自证变异作用在了被测的那份文件上);
  - 还原用开跑前保存的原始字节回写, 放在 finally 里; 不用 git checkout;
  - 记 summary 行和每条失败的首行信息, 不只记条数; collection 期出错 (语法错) 单独标出来。
"""
from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BP = "deploy/public-net/boot_probe.py"
SVC = "deploy/public-net/sdtm-rag-public-boot-probe.service"
TMR = "deploy/public-net/sdtm-rag-public-boot-probe.timer"
TGT = "deploy/public-net/isolation_targets.env"
WF = ".gitea/workflows/sdtm-rag.yml"
TESTS = ["tests/test_boot_isolation_probe.py", "tests/test_workflow_conditions.py"]

# (编号, 拆的是哪道防线, 文件, 原文, 换成)。M01–M25 是审查前就有的 (随代码改动调整了锚点); R 开头的是独立审查者第一轮
# 做过的 12 个 (其中 11 个当时存活, R07 当时就是红的; 见 REVIEW_code-reviewer_v1.md 第 5 节); F01–F14 对应第一轮审查后
# 新加的防线; F15–F20 对应复核 (REVIEW_code-reviewer_v2.md) 之后的改动, 其中 F15–F17 是审查者复核时存活的 Q01、Q02、Q04;
# F21–F22 对应第三轮聚焦复核 (REVIEW_code-reviewer_v3.md) 之后的改动。
MUTATIONS = [
    ("M01", "judge 说 FAIL 就当泄漏 (外网不通、源地址不在网段也会停)", BP,
     '    if hit:\n        return LEAK, [f"leak:{token(t)}" for t in hit], lines\n',
     '    if hit or verdict == "FAIL":\n        return LEAK, [f"leak:{token(t)}" for t in hit] or ["judge-fail"], lines\n'),
    ("M02", "无结论也停连接器", BP,
     "            if n < budget:\n                wait = cfg.confirm_wait if leaks else cfg.interval\n",
     "            if kind == INCONCLUSIVE:\n                stop_connector(cfg, run, sleep, log)\n"
     "            if n < budget:\n                wait = cfg.confirm_wait if leaks else cfg.interval\n"),
    ("M03", "泄漏判定不看源地址", BP,
     '    if not in_net(isolated.get("src"), subnet):\n        return []\n    states = isolated.get("lan")\n',
     '    states = isolated.get("lan")\n'),
    ("M04", "观测到一次泄漏就停 (不复测)", BP,
     "LEAKS_TO_STOP = 2 ", "LEAKS_TO_STOP = 1 "),
    ("M05", "dry-run 也照停", BP,
     "        if cfg.act:\n            try:\n", "        if True:\n            try:\n"),
    ("M06", "改了参数的运行照样有权停", BP,
     '    elif changed:\n        act, mode = False, "dry-run-forced-by:" + ",".join(changed)\n',
     '    elif changed:\n        act, mode = True, "dry-run-forced-by:" + ",".join(changed)\n'),
    ("M07", "确认泄漏也不停 (反方向)", BP,
     "        if cfg.act:\n            try:\n", "        if False:\n            try:\n"),
    ("M08", "停错容器 (停成公开实例)", BP,
     'CONNECTOR = "sdtm-rag-public-cloudflared"', 'CONNECTOR = "sdtm-rag-public-api"'),
    ("M09", "judge 给 PASS 就通过, 不核对观测是否覆盖清单", BP,
     '    if verdict == "PASS" and not reasons:\n', '    if verdict == "PASS":\n'),
    ("M10", "内网目标不校验私有网段", BP,
     "        if not any(ip in net for net in _RFC1918):\n", "        if False:\n"),
    ("M11", "内网目标可以写公开子网里的其他地址", BP,
     "        if in_net(host, subnet) and ip != ipaddress.IPv4Address(GATEWAY):\n", "        if False:\n"),
    ("M12", "泄漏一次、复测通过时给 PASS", BP,
     "            elif leaks:\n                rechecks.append(kind)",
     "            elif leaks and kind != PASS:\n                rechecks.append(kind)"),
    ("M13", "中断信号会被对照侧的宽泛 except 吞掉", BP,
     "class Interrupted(BaseException):", "class Interrupted(Exception):"),
    ("M14", "不核对连接器是否真的停了", BP,
     '        if s.returncode == 0 and running == "false":\n            return "connector-stopped"\n',
     '        if r.returncode == 0:\n            return "connector-stopped"\n'),
    ("M15", "探测容器允许拉镜像", BP, '"--pull", "never", ', ""),
    ("M16", "探测容器跑在默认网桥而不是公开网络", BP,
     '"--network", cfg.network, "--entrypoint"', '"--network", "bridge", "--entrypoint"'),
    ("M17", "状态不是字符串的输出放进判定", BP,
     "        if not all(isinstance(k, str) and isinstance(v, str) for k, v in obs[side].items()):\n",
     "        if False:\n"),
    ("M18", "容器输出里的换行原样进日志", BP,
     'return "".join(c if c.isprintable() else "?" for c in str(text))[:limit]', "return str(text)[:limit]"),
    ("M19", "单元的 ExecStart 带上 --dry-run (永远不会停)", SVC,
     "boot_probe.py\n", "boot_probe.py --dry-run\n"),
    ("M20", "服务进了开机事务", SVC,
     "TimeoutStopSec=4min\n", "TimeoutStopSec=4min\n\n[Install]\nWantedBy=multi-user.target\n"),
    ("M21", "定时器开机 10 秒就触发 (早于巡检第一轮)", TMR, "OnBootSec=2min", "OnBootSec=10s"),
    ("M22", "清单少一个内网目标", TGT, " 192.168.100.58:443", ""),
    # M23–M25 在第二段换过: 原来三个打的是「workflow 读清单文件」, 那个改动这次没有带进 main (设计文档第 12 节 Q3)
    ("M23", "workflow 的内网目标与清单文件不一致 (换了一个端口)", WF,
     "192.168.5.15:8000 192.168.5.2:22", "192.168.5.15:8501 192.168.5.2:22"),
    ("M24", "workflow 的外网目标比清单文件少一个", WF,
     "api.openai.com:443 region1.v2.argotunnel.com:7844", "api.openai.com:443"),
    ("M25", "workflow 的步骤里另行赋值, 盖掉核对过的内网目标", WF,
     "          python3 deploy/kbsync/kbsync.py deploy-public ",
     "          ISOLATION_LAN=10.201.8.1:22\n          python3 deploy/kbsync/kbsync.py deploy-public "),
    # M26、M27 是第二段的独立审查 (REVIEW_security-reviewer_v4.md 建议 1) 找出来、当时存活的两种
    ("M26", "workflow 的步骤里用 read 另行赋值", WF,
     "          python3 deploy/kbsync/kbsync.py deploy-public ",
     "          read -r ISOLATION_LAN <<< 10.201.8.1:22\n          python3 deploy/kbsync/kbsync.py deploy-public "),
    ("M27", "kbsync 命令行上再给一次 --isolation-lan (后者生效)", WF,
     '--isolation-lan "$ISOLATION_LAN" ', '--isolation-lan "$ISOLATION_LAN" --isolation-lan 10.201.8.1:22 '),
    # ── 审查者做过、当时存活的 ──
    ("R01", "探测容器的超时改成 1 秒", BP,
     "limit = cfg.connect_timeout * (len(cfg.lan) + len(cfg.egress)) + RUN_SLACK", "limit = 1.0"),
    ("R02", "默认的对照侧一个目标都不探", BP,
     "probe_mod.probe(cfg.lan, [], cfg.connect_timeout))", "probe_mod.probe([], [], cfg.connect_timeout))"),
    ("R03", "sh 不接超时", BP,
     "    except subprocess.TimeoutExpired:\n", "    except ZeroDivisionError:\n"),
    ("R04", "sh 不接 OSError (命令不存在)", BP,
     '    except OSError as e:\n        return Proc(127, "", f"{type(e).__name__}: {e}")\n',
     '    except ZeroDivisionError as e:\n        return Proc(127, "", f"{type(e).__name__}: {e}")\n'),
    ("R05", "顶层不兜异常", BP,
     "    except Exception as e:   # noqa: BLE001 — 脚本自己出错不等于隔离失效: 记未验证, 不停连接器\n"
     '        return unverified(f"internal-error',
     "    except ZeroDivisionError as e:   # noqa: BLE001 — 脚本自己出错不等于隔离失效: 记未验证, 不停连接器\n"
     '        return unverified(f"internal-error'),
    ("R06a", "脚本出错时停连接器 (顶层)", BP,
     '        return unverified(f"internal-error:{type(e).__name__}", f"脚本出错: {type(e).__name__}: {e}")\n',
     '        sh([args.docker, "stop", CONNECTOR])\n'
     '        return unverified(f"internal-error:{type(e).__name__}", f"脚本出错: {type(e).__name__}: {e}")\n'),
    ("R06b", "脚本出错时停连接器 (观测循环里)", BP,
     '        log.detail(f"脚本出错, 没有停连接器: {type(e).__name__}: {e}")\n',
     '        stop_connector(cfg, run, sleep, log)\n        log.detail(f"脚本出错, 没有停连接器: {type(e).__name__}: {e}")\n'),
    ("R07", "被中断时停连接器", BP,
     '        log.detail(f"被 {e} 中断, 没有停连接器")\n',
     '        stop_connector(cfg, run, sleep, log)\n        log.detail(f"被 {e} 中断, 没有停连接器")\n'),
    ("R08", "清单与探测脚本的摘要对调", BP,
     '"targets": sha(raw), "probe": sha(script)', '"targets": sha(script), "probe": sha(raw)'),
    ("R09", "docker stop 的超时改成 1 秒", BP, "STOP_TIMEOUT = 60.0 ", "STOP_TIMEOUT = 1.0 "),
    ("R10", "JOURNAL_STREAM 写错 (结果行永远不带优先级)", BP,
     'os.environ.get("JOURNAL_STREAM")', 'os.environ.get("JOURNAL_STREAMX")'),
    ("R11", "开机时刻恒为 unknown", BP,
     "                return utc(float(line.split()[1]))\n", '                return "unknown"\n'),
    ("R12", "对照侧的连接超时改成 0.001 秒", BP,
     "probe_mod.probe(cfg.lan, [], cfg.connect_timeout))", "probe_mod.probe(cfg.lan, [], 0.001))"),
    # ── 审查后新加的防线 ──
    ("F01", "确认泄漏后仍响应中断 (停到一半被打断会记成未验证)", BP,
     "                    shield()     # 结论已定", "                    pass         # 结论已定"),
    ("F02", "停的过程出错时不兜 (结论不再是 FAIL)", BP,
     "            except Exception as e:   # noqa: BLE001 — 停的过程出错: 结论仍是 FAIL, 写明没能确认停掉\n",
     "            except ZeroDivisionError as e:   # noqa: BLE001 — 停的过程出错: 结论仍是 FAIL, 写明没能确认停掉\n"),
    ("F03", "对照侧只在隔离侧之后探一次", BP,
     '                ctl = merge_controls(before, control_side("after"), cfg.lan)\n',
     '                ctl = control_side("after")\n'),
    ("F04", "对照侧两次里有一次可达就算有对照", BP,
     "            out[t] = a[t] if a[t] not in LEAK_STATES else b[t]\n",
     "            out[t] = a[t] if a[t] in LEAK_STATES else b[t]\n"),
    ("F05", "见过泄漏之后仍用 300 秒的间隔", BP,
     "wait = cfg.confirm_wait if leaks else cfg.interval", "wait = cfg.interval"),
    ("F06", "泄漏后只复测 1 次", BP, "RECHECKS = 3 ", "RECHECKS = 1 "),
    ("F07", "日志写不出去时异常往外抛 (会挡住停连接器)", BP,
     "        with contextlib.suppress(Exception):   # 日志写不出去不能决定停不停连接器\n            self.write(line)\n",
     "        self.write(line)\n"),
    ("F08", "运行锁形同虚设", BP,
     "            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)\n            return handle\n",
     "            return handle\n"),
    ("F09", "参数允许前缀缩写 (--dril 等于 --drill-act)", BP, "allow_abbrev=False)", "allow_abbrev=True)"),
    ("F10", "参数写错时走 argparse 默认的退出 (退出码 2, 没有结果行)", BP,
     '        raise ConfigError(f"参数不对: {message}")\n', "        super().error(message)\n"),
    ("F11", "judge 抛异常时泄漏的证据丢掉", BP,
     '    except Exception as e:   # noqa: BLE001\n        verdict, lines = "ERROR"',
     '    except ZeroDivisionError as e:   # noqa: BLE001\n        verdict, lines = "ERROR"'),
    ("F12", "中断 / 出错时结果行不带「之前观测到过泄漏」", BP,
     '        return [f"leaks-seen:{leaks}"] if leaks else []\n', "        return []\n"),
    ("F13", "单元去掉 KillMode=mixed", SVC, "KillMode=mixed\n", ""),
    ("F14", "单元的 TimeoutStopSec 短于停连接器的最坏用时", SVC, "TimeoutStopSec=4min\n", "TimeoutStopSec=90s\n"),
    # ── 复核之后 ──
    ("F15", "运行锁的句柄没留住 (拿到就被回收, 锁立刻失效)", BP,
     "        lock = acquire_lock(args.lock_file, wait=LOCK_WAIT if cfg.act else 0.0, log=log)   # noqa: F841\n",
     "        acquire_lock(args.lock_file, wait=LOCK_WAIT if cfg.act else 0.0, log=log)\n"),
    ("F16", "标准输出坏了不改写标准错误", BP,
     "    for stream in (sys.stdout, sys.stderr):\n", "    for stream in (sys.stdout,):\n"),
    ("F17", "确认泄漏后只屏蔽 SIGTERM, 不屏蔽 SIGINT", BP,
     "    for sig in (signal.SIGTERM, signal.SIGINT):\n        signal.signal(sig, signal.SIG_IGN)\n",
     "    for sig in (signal.SIGTERM,):\n        signal.signal(sig, signal.SIG_IGN)\n"),
    ("F18", "有权停的正式运行不等锁 (被抢先的只观测运行挤掉)", BP,
     "wait=LOCK_WAIT if cfg.act else 0.0", "wait=0.0"),
    ("F19", "只观测的运行也等锁 (人工运行会卡住二十分钟)", BP,
     "wait=LOCK_WAIT if cfg.act else 0.0", "wait=LOCK_WAIT"),
    ("F20", "见过泄漏后总观测次数变少", BP,
     "                budget = max(budget, n + cfg.rechecks)\n", "                budget = n + cfg.rechecks\n"),
    ("F21", "等锁的等待吞掉中断 (第三轮复核时存活的 U02)", BP,
     "        sleep(LOCK_POLL)\n", "        with contextlib.suppress(BaseException):\n            sleep(LOCK_POLL)\n"),
    ("F22", "加锁的任何错误都当成「另一个实例在跑」", BP,
     "        except BlockingIOError:      # 被别的实例占着", "        except OSError:      # 被别的实例占着"),
]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run_tests() -> tuple[str, list[str], int]:
    # COLUMNS 调大: 短摘要里每条失败后面跟着的首行信息不被截断 (规则 5: 只记条数分不出「红对了」和「红错了原因」)
    r = subprocess.run([str(ROOT / ".venv/bin/python"), "-m", "pytest", *TESTS, "-q", "-o", "addopts=", "-p",
                        "no:cacheprovider", "-rfE", "--tb=no", "-o",
                        "disable_test_id_escaping_and_forfeit_all_rights_to_community_support=True"],
                       cwd=ROOT, capture_output=True, text=True, env={**os.environ, "COLUMNS": "600"})
    lines = r.stdout.strip().splitlines()
    summary = lines[-1] if lines else "(没有输出)"
    failed = [ln for ln in lines if ln.startswith(("FAILED ", "ERROR "))]
    return summary, failed, r.returncode


def main() -> int:
    shard, total = (int(x) for x in sys.argv[sys.argv.index("--shard") + 1].split("/")) if "--shard" in sys.argv else (1, 1)
    assert 1 <= shard <= total
    todo = MUTATIONS[shard - 1::total]
    dirty = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    if dirty:
        print("工作区不干净, 拒跑:\n" + dirty, file=sys.stderr)
        return 2
    originals = {p: (ROOT / p).read_bytes() for p in {m[2] for m in MUTATIONS}}       # 冻结的基线, 全程只读
    baseline, failed, rc = run_tests()
    if rc != 0:
        print("基线不是全绿, 拒跑: " + baseline, file=sys.stderr)
        return 2
    print(f"# 变异验证结果\n\n基线提交 `{head}`; 基线: `{baseline}`\n")
    print("| # | 拆掉的防线 | 文件 | summary 行 | 变红的测试 (首行信息) |\n|---|---|---|---|---|")
    survived, invalid = [], []
    for mid, what, path, old, new in todo:
        target = ROOT / path
        before = target.read_bytes()
        if sha(before) != sha(originals[path]):
            print(f"{mid}: {path} 与基线不同 (上一个变异没还原干净?), 拒跑", file=sys.stderr)
            return 2
        text = before.decode("utf-8")
        if text.count(old) != 1:
            print(f"{mid}: 原文在 {path} 里出现 {text.count(old)} 次, 应恰好 1 次", file=sys.stderr)
            return 2
        try:
            target.write_bytes(text.replace(old, new).encode("utf-8"))
            back = target.read_bytes()
            assert sha(back) != sha(before), f"{mid}: 写回后 sha256 没变"
            assert new.encode("utf-8") in back, f"{mid}: 新内容不在文件里"
            summary, failed, rc = run_tests()
        finally:
            target.write_bytes(originals[path])
        assert sha(target.read_bytes()) == sha(originals[path]), f"{mid}: 没还原干净"
        collect_error = any(ln.startswith("ERROR ") for ln in failed) or "error" in summary and "failed" not in summary
        if rc == 0:
            survived.append(mid)
        if collect_error:      # 变异把文件改坏到收集不了测试: 这不算「测试抓住了」, 这个变异本身无效
            invalid.append(mid)
        # 失败信息里的本机绝对路径 (带用户名、临时目录) 不进留档
        tidy = [re.sub(r"/(?:private/)?var/folders/\S+", "<临时目录>", ln.replace(str(ROOT), "<仓库根>")) for ln in failed]
        shown = [re.sub(r"\s+", " ", ln).replace("|", "\\|").replace("tests/test_boot_isolation_probe.py::", "")
                 .replace("tests/test_workflow_conditions.py::", "wf::")[:330] for ln in tidy[:4]]
        if len(failed) > 4:
            shown.append(f"…… 共 {len(failed)} 条")
        cell = "<br>".join(shown) or "**（没有测试变红）**"
        if collect_error:
            cell = "**collection 期出错, 不算测试抓住:** " + cell
        print(f"| {mid} | {what} | `{path}` | `{summary}` | {cell} |")
    after, _, rc = run_tests()
    clean = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    print(f"\n全部还原后再跑一遍: `{after}`; `git status --porcelain` 输出{'为空' if not clean else ': ' + clean}")
    print(f"\n存活的变异 (没有任何测试变红): {', '.join(survived) or '无'}")
    print(f"\n无效的变异 (collection 期出错): {', '.join(invalid) or '无'}")
    print(f"\n本份 {len(todo)} 个变异 (第 {shard}/{total} 份), 清单共 {len(MUTATIONS)} 个")
    return 0 if not survived and not invalid and rc == 0 and not clean else 1


if __name__ == "__main__":
    sys.exit(main())
