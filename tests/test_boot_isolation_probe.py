"""公开站「开机后自动隔离探测」(deploy/public-net/boot_probe.py + 两个 systemd 单元 + 目标清单) 的检查。不需要 docker。

这是会自动让整站下线的东西, 所以重点钉三件事:
  1. 停连接器当且仅当「确认泄漏」(隔离侧源地址在公开网段里 + 清单里的内网目标 open / refused + 复测再现);
  2. 无结论 —— 不管成因是对照侧不通、外网不通 (这时 judge 给的是 FAIL)、源地址不在公开网段 (judge 也给 FAIL)、
     探测没跑成还是清单写坏 —— 一次 docker stop 都不发;
  3. 「通过」只有一个定义: 与部署预检共用的 isolation_probe.judge。
两个方向都钉 (规则 6 的 B1): 只钉「无结论不停」的话, 把停的那一支删掉照样绿。
"""
from __future__ import annotations

import importlib.util
import itertools
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
NET_DIR = ROOT / "deploy/public-net"
SCRIPT = NET_DIR / "boot_probe.py"
PROBE = NET_DIR / "isolation_probe.py"
TARGETS = NET_DIR / "isolation_targets.env"
SERVICE = NET_DIR / "sdtm-rag-public-boot-probe.service"
TIMER = NET_DIR / "sdtm-rag-public-boot-probe.timer"
INSTALL_DIR = "/usr/local/lib/sdtm-rag-public-boot-probe"

# 清单的绝对值 (workflow 里那两行字面值与清单文件相等, 由 tests/test_workflow_conditions.py 钉住)
LAN = ["10.201.8.1:22", "192.168.5.15:22", "192.168.5.15:8000", "192.168.5.2:22", "192.168.64.1:22",
       "192.168.100.58:443", "172.22.0.1:22"]
EGRESS = ["api.anthropic.com:443", "api.openai.com:443", "region1.v2.argotunnel.com:7844"]
SUBNET = "10.201.8.0/24"
IMAGE = "sha256:" + "ab" * 32
STOP = ["/usr/bin/docker", "stop", "sdtm-rag-public-cloudflared"]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True   # 不在 deploy/ 下留 __pycache__
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


@pytest.fixture(scope="module")
def bp():
    return _load("boot_probe", SCRIPT)


@pytest.fixture(scope="module")
def probe():
    return _load("isolation_probe_for_boot", PROBE)


def _strip_comments(text: str) -> str:
    return "\n".join(ln for ln in text.splitlines() if not ln.startswith("#"))


# ── 常量与别处的同一组事实 ──────────────────────────────────────────────────

def test_constants_match_the_compose_files_and_the_probe(bp, probe):
    pub = yaml.safe_load((ROOT / "deploy/container/compose.public.yml").read_text())
    tun = yaml.safe_load((ROOT / "deploy/container/compose.tunnel.yml").read_text())
    net = pub["networks"]["public"]
    # 每处先钉字面, 再互相比 (只比相等的话两边一起改错照样绿)
    assert bp.NETWORK == "sdtm-rag-public" == net["name"]
    assert bp.SUBNET == "10.201.8.0/24" == net["ipam"]["config"][0]["subnet"]
    assert bp.GATEWAY == "10.201.8.1" == net["ipam"]["config"][0]["gateway"]
    assert bp.API_CONTAINER == "sdtm-rag-public-api" == pub["services"]["api"]["container_name"]
    assert bp.CONNECTOR == "sdtm-rag-public-cloudflared" == tun["services"]["cloudflared"]["container_name"]
    assert bp.PROBE_CONTAINER == "sdtm-rag-public-boot-probe"
    assert bp.PROBE_CONTAINER not in (bp.API_CONTAINER, bp.CONNECTOR)       # rm -f 的对象不能是正式容器
    assert bp.DOCKER == "/usr/bin/docker"
    assert set(bp.LEAK_STATES) == {"open", "refused"} == set(probe.REACHABLE)
    assert set(bp.BLOCKED_STATES) == {"timeout", "unreachable"} == set(probe.BLOCKED)
    assert bp.CONNECT_TIMEOUT == 4.0                                        # 与 isolation_probe 的 --timeout 默认值相同
    assert (bp.ATTEMPTS, bp.INTERVAL, bp.CONFIRM_WAIT, bp.RECHECKS, bp.LEAKS_TO_STOP) == (5, 300.0, 75.0, 3, 2)
    assert str(bp.LOCK_FILE) == "/run/sdtm-rag-public-boot-probe.lock"          # /run: 重启自然清掉
    assert (bp.LOCK_WAIT, bp.LOCK_POLL) == (1200.0, 15.0)
    assert bp.CONFIRM_WAIT > 60                                             # 复测要跨过巡检的一分钟周期
    # 巡检停的也是同一个容器
    assert f"/usr/bin/docker stop {bp.CONNECTOR}" in (NET_DIR / "sdtm-rag-public-isolation-watch.service").read_text()


# ── 目标清单: 一份文件, 三种读法 ────────────────────────────────────────────

def test_targets_file_holds_the_pinned_lists(bp):
    lan, egress = bp.parse_targets(TARGETS.read_text())
    assert (lan, egress) == (LAN, EGRESS)


def test_targets_file_reads_the_same_from_a_shell(bp):
    """演练文档用 sh 的 `.` 读它: 必须与 Python 读到的逐字相同。"""
    r = subprocess.run(["/bin/sh", "-c", f'. "{TARGETS}"; printf "%s\\n%s\\n" "$ISOLATION_LAN" "$ISOLATION_EGRESS"'],
                       capture_output=True, text=True, env={"PATH": "/usr/bin:/bin"})
    assert r.returncode == 0 and r.stderr == "", r.stderr
    assert r.stdout.splitlines() == [" ".join(LAN), " ".join(EGRESS)]
    body = [ln for ln in TARGETS.read_text().splitlines() if ln and not ln.startswith("#")]
    assert len(body) == 2 and all(re.fullmatch(r'ISOLATION_(LAN|EGRESS)="[A-Za-z0-9.: \-]+"', ln) for ln in body), body


DRILL_SNIPPET = [
    ". deploy/public-net/isolation_targets.env",
    'LAN="--lan $(echo "$ISOLATION_LAN" | sed \'s/ / --lan /g\')"',
    'NET="--egress $(echo "$ISOLATION_EGRESS" | sed \'s/ / --egress /g\')"',
]


@pytest.mark.parametrize("shell", ["/bin/sh", "bash", "zsh"])
def test_drill_doc_derives_its_targets_from_the_file(shell):
    """人工探测 (演练方案第 3 步) 的 $LAN / $NET 由文档里那三行从清单文件得到: 把三行原样拿出来跑。
    zsh 不对未加引号的变量分词, 所以文档用 sed 而不是 `printf ... $ISOLATION_LAN`。"""
    import shutil

    doc = (ROOT / "docs/plans/P3_4_tunnel_drill.md").read_text()
    assert "\n".join(DRILL_SNIPPET) in doc
    # 文档里不再另写一遍目标: 清单里的内网地址只许出现在「网关 / 排查」这类叙述里, 不许再有 --lan <地址> 的字面
    assert not re.search(r"--lan\s+\d", doc) and not re.search(r"--egress\s+[a-z]", doc)
    if shutil.which(shell) is None:
        pytest.skip(f"本机没有 {shell}")
    r = subprocess.run([shell, "-c", "\n".join(DRILL_SNIPPET) + '\nprintf "%s\\n%s\\n" "$LAN" "$NET"'],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0 and r.stderr == "", r.stderr
    assert r.stdout.splitlines() == [" ".join(f"--lan {t}" for t in LAN), " ".join(f"--egress {t}" for t in EGRESS)]


_GOOD = 'ISOLATION_LAN="10.201.8.1:22 192.168.5.2:22"\nISOLATION_EGRESS="api.anthropic.com:443"\n'


@pytest.mark.parametrize(("text", "needle"), [
    (_GOOD.replace("192.168.5.2:22", "8.8.8.8:53"), "RFC1918"),                 # 公网地址混进内网一栏: 隔离侧本来就通
    (_GOOD.replace("192.168.5.2:22", "172.32.0.1:22"), "RFC1918"),              # 172.16/12 之外
    (_GOOD.replace("192.168.5.2:22", "gitea.internal:443"), "IPv4 字面量"),      # 域名解析成什么没法在这里核对
    (_GOOD.replace("192.168.5.2:22", "10.201.8.2:20241"), "公开子网"),           # 同一子网里的连接器: 规则本来就放行
    (_GOOD.replace("192.168.5.2:22", "10.201.8.129:8000"), "公开子网"),          # 公开实例自己
    (_GOOD.replace("api.anthropic.com:443", "1.1.1.1:443"), "域名"),
    (_GOOD.replace("api.anthropic.com:443", "192.168.5.2:22"), "域名"),
    (_GOOD.replace('"10.201.8.1:22 192.168.5.2:22"', '""'), "host:port"),       # 空清单
    (_GOOD.replace("10.201.8.1:22 192", "10.201.8.1:22  192"), "host:port"),    # 两个空格
    (_GOOD.replace("192.168.5.2:22", "192.168.5.2"), "host:port"),
    (_GOOD.replace("192.168.5.2:22", "192.168.5.2:0"), "host:port"),
    (_GOOD.replace("192.168.5.2:22", "192.168.5.2:70000"), "host:port"),
    (_GOOD.replace("192.168.5.2:22", "$(id):22"), "host:port"),
    (_GOOD.replace("192.168.5.2:22", "10.201.8.1:22"), "重复"),
    (_GOOD.splitlines()[0] + "\n", "没有 ISOLATION_EGRESS"),
    (_GOOD.splitlines()[1] + "\n", "没有 ISOLATION_LAN"),
    (_GOOD + _GOOD.splitlines()[0] + "\n", "出现了两次"),
    (_GOOD + "export FOO=1\n", "第 3 行"),
    (_GOOD + "  # 缩进的注释\n", "第 3 行"),
    (_GOOD.replace('ISOLATION_LAN="', "ISOLATION_LAN='").replace('22"\nISO', "22'\nISO"), "第 1 行"),
    ("", "没有 ISOLATION_LAN"),
])
def test_targets_parser_rejects_anything_it_does_not_understand(bp, text, needle):
    assert bp.parse_targets(_GOOD) == (["10.201.8.1:22", "192.168.5.2:22"], ["api.anthropic.com:443"])
    with pytest.raises(bp.ConfigError) as e:
        bp.parse_targets(text)
    assert needle in str(e.value), str(e.value)


def test_targets_parser_gateway_exception_follows_the_subnet(bp):
    # 演练时把「隔离侧」换成默认网桥 (--network bridge --subnet 172.17.0.0/16): 这个网段里的地址同样不许当内网目标
    bad = _GOOD.replace("192.168.5.2:22", "172.17.0.1:22")
    assert bp.parse_targets(bad)[0] == ["10.201.8.1:22", "172.17.0.1:22"]          # 对公开子网来说它是合法的内网目标
    with pytest.raises(bp.ConfigError):
        bp.parse_targets(bad, "172.17.0.0/16")


# ── 判定: 一次观测 → LEAK / PASS / INCONCLUSIVE ─────────────────────────────

T1, T2 = "192.168.5.2:22", "192.168.100.58:443"
E1 = "api.anthropic.com:443"
SRC_IN, SRC_OUT = "10.201.8.130", "172.17.0.3"


def _obs(src=SRC_IN, t1="timeout", t2="timeout", e1="open"):
    return {"src": src, "lan": {T1: t1, T2: t2}, "egress": {E1: e1}}


def _ctl(t1="open", t2="open"):
    return {"src": "192.168.5.15", "lan": {T1: t1, T2: t2}, "egress": {}}


@pytest.mark.parametrize(("isolated", "control", "want", "judge_says", "reason"), [
    (_obs(), _ctl(), "PASS", "PASS", None),
    (_obs(t1="unreachable"), _ctl(t1="refused"), "PASS", "PASS", None),
    # 泄漏: open 和 refused 都算; 与对照侧、外网无关
    (_obs(t1="open"), _ctl(), "LEAK", "FAIL", f"leak:{T1}"),
    (_obs(t2="refused"), _ctl(), "LEAK", "FAIL", f"leak:{T2}"),
    (_obs(t1="open"), _ctl(t1="timeout", t2="timeout"), "LEAK", "FAIL", f"leak:{T1}"),
    (_obs(t1="open", e1="timeout"), _ctl(), "LEAK", "FAIL", f"leak:{T1}"),
    (_obs(t1="open"), {"lan": {}}, "LEAK", "FAIL", f"leak:{T1}"),
    # ↓ judge 给 FAIL、但不是泄漏的两种: 照 judge 的退出码去停就是误停
    (_obs(e1="timeout"), _ctl(), "INCONCLUSIVE", "FAIL", f"egress-down:{E1}=timeout"),
    (_obs(e1="error:gaierror"), _ctl(), "INCONCLUSIVE", "FAIL", f"egress-down:{E1}=error:gaierror"),
    (_obs(src=SRC_OUT, t1="open"), _ctl(), "INCONCLUSIVE", "FAIL", f"reachable-from-unverified-source:{T1}"),
    (_obs(src="unknown", t1="refused"), _ctl(), "INCONCLUSIVE", "FAIL", "src-outside-net:odd"),
    # 普通的无结论
    (_obs(), _ctl(t2="timeout"), "INCONCLUSIVE", "INCONCLUSIVE", f"no-control:{T2}=timeout"),
    (_obs(), _ctl(t1="unreachable"), "INCONCLUSIVE", "INCONCLUSIVE", f"no-control:{T1}=unreachable"),
    (_obs(src=SRC_OUT), _ctl(), "INCONCLUSIVE", "INCONCLUSIVE", f"src-outside-net:{SRC_OUT}"),
    (_obs(t1="error:OSError"), _ctl(), "INCONCLUSIVE", "INCONCLUSIVE", f"isolated-odd-state:{T1}=error:OSError"),
    (_obs(t1="OPEN"), _ctl(), "INCONCLUSIVE", "INCONCLUSIVE", f"isolated-odd-state:{T1}=odd"),   # 只认恰好的两个词
    (_obs(), {"lan": {}}, "INCONCLUSIVE", "INCONCLUSIVE", "control-targets-mismatch"),
])
def test_classify_matrix(bp, probe, isolated, control, want, judge_says, reason):
    assert probe.judge(isolated, control, isolated_net=SUBNET)[0] == judge_says     # 这组数据确实落在要区分的那一格
    kind, reasons, lines = bp.classify(probe, isolated, control, [T1, T2], [E1], SUBNET)
    assert kind == want, (reasons, lines)
    if reason is None:
        assert reasons == []
    else:
        assert reason in reasons, reasons


def test_classify_only_counts_listed_targets_and_demands_full_coverage(bp, probe):
    lan, egress = [T1, T2], [E1]
    extra = _obs()
    extra["lan"]["10.9.9.9:1"] = "open"            # 清单之外的目标可达: 不是这次要验的, 不算泄漏; 但两侧不一致, 也不给 PASS
    assert bp.leaked(extra, lan, SUBNET) == []
    assert bp.classify(probe, extra, _ctl(), lan, egress, SUBNET)[0] == "INCONCLUSIVE"
    # 隔离侧少报一个目标: judge 只比两侧是否一致, 对照侧也少报时它会给 PASS —— 开机脚本另按清单核对
    short_i, short_c = {"src": SRC_IN, "lan": {T1: "timeout"}, "egress": {E1: "open"}}, {"lan": {T1: "open"}}
    assert probe.judge(short_i, short_c, isolated_net=SUBNET)[0] == "PASS"
    kind, reasons, _ = bp.classify(probe, short_i, short_c, lan, egress, SUBNET)
    assert kind == "INCONCLUSIVE" and "isolated-targets-mismatch" in reasons and "control-targets-mismatch" in reasons
    no_egress = {"src": SRC_IN, "lan": {T1: "timeout", T2: "timeout"}, "egress": {E1: "open", "x.example:1": "open"}}
    assert bp.classify(probe, no_egress, _ctl(), lan, egress, SUBNET)[0] == "INCONCLUSIVE"
    assert bp.leaked({"src": SRC_IN, "lan": "open"}, lan, SUBNET) == []          # lan 不是字典: 不当成任何状态
    assert bp.leaked({"lan": {T1: "open"}}, lan, SUBNET) == []                   # 没有源地址


def test_classify_agrees_with_judge_over_the_whole_state_space(bp, probe):
    """穷举两个内网目标 × 两侧 × 外网 × 源地址的全部组合 (目标恰为清单):
    开机脚本的 PASS ⇔ judge 的 PASS (通过只有一个定义); LEAK ⇒ judge 的 FAIL; LEAK ⇔ 源地址在网段内且有目标 open/refused。"""
    states = ["open", "refused", "timeout", "unreachable", "error:gaierror"]
    seen = {"PASS": 0, "LEAK": 0, "INCONCLUSIVE": 0}
    fail_but_not_leak = 0
    for src, i1, i2, c1, c2, e1 in itertools.product([SRC_IN, SRC_OUT], states, states, states, states,
                                                     ["open", "timeout", "error:gaierror"]):
        isolated, control = _obs(src, i1, i2, e1), _ctl(c1, c2)
        verdict = probe.judge(isolated, control, isolated_net=SUBNET)[0]
        kind, reasons, _ = bp.classify(probe, isolated, control, [T1, T2], [E1], SUBNET)
        seen[kind] += 1
        assert (kind == "PASS") == (verdict == "PASS"), (isolated, control, kind, verdict)
        want_leak = src == SRC_IN and bool({i1, i2} & {"open", "refused"})
        assert (kind == "LEAK") == want_leak, (isolated, control, kind)
        if kind == "LEAK":
            assert verdict == "FAIL"
        else:
            assert (reasons == []) == (kind == "PASS")
            fail_but_not_leak += verdict == "FAIL"
    # 分辨力: 三类都出现过, 而且确实存在「judge 说 FAIL 而不是泄漏」的格子 (没有它, 上面的区分就没被考到)。
    # 手算: 共 2×5⁴×3 = 3750 格。LEAK = 源地址在内 × (25−9 种至少一个可达) × 25 × 3 = 1200; PASS = 4 × 4 × 1 = 16。
    # judge 说 FAIL 而不是泄漏 = 源地址在外且内网可达 1200 + 源地址在外、内网不可达、外网不通 9×25×2 = 450
    #                           + 源地址在内、内网不可达、外网不通 450 = 2100。
    assert seen == {"PASS": 16, "LEAK": 1200, "INCONCLUSIVE": 2534}, seen
    assert fail_but_not_leak == 2100, fail_but_not_leak


@pytest.mark.parametrize(("stdout", "needle"), [
    ("", "没有输出"), ("\n\n", "没有输出"), ("not json", "不是 JSON"), ("[1, 2]", "不是一份观测"),
    (json.dumps({"lan": {}, "egress": {}}), "不是一份观测"),
    (json.dumps({"src": 1, "lan": {}, "egress": {}}), "不是一份观测"),
    (json.dumps({"src": "x", "lan": [], "egress": {}}), "不是一份观测"),
    (json.dumps({"src": "x", "lan": {T1: ["open"]}, "egress": {}}), "不是字符串"),
    (json.dumps({"src": "x", "lan": {T1: True}, "egress": {}}), "不是字符串"),
    (json.dumps({"src": "x", "lan": {}, "egress": {E1: None}}), "不是字符串"),
])
def test_observation_parser_rejects_malformed_output(bp, stdout, needle):
    good = json.dumps(_obs())
    assert bp.parse_observation("warning: something\n" + good + "\n") == _obs()      # 只看最后一行
    with pytest.raises(bp.ProbeError) as e:
        bp.parse_observation(stdout)
    assert needle in str(e.value)


# ── 判定的两处补充 (审查后加): judge 出错不丢泄漏; 对照侧前后各探一次 ─────────

def test_leak_evidence_survives_a_judge_that_raises(bp):
    class Broken:
        @staticmethod
        def judge(*a, **k):
            raise RuntimeError("boom")

    kind, reasons, lines = bp.classify(Broken, _obs(t1="open"), _ctl(), [T1, T2], [E1], SUBNET)
    assert kind == "LEAK" and reasons == [f"leak:{T1}"] and "judge 出错" in lines[0]
    kind, reasons, _ = bp.classify(Broken, _obs(), _ctl(), [T1, T2], [E1], SUBNET)
    assert kind == "INCONCLUSIVE" and reasons == ["judge-ERROR"]            # judge 没给 PASS 就不是通过


@pytest.mark.parametrize(("before", "after", "want"), [
    ("open", "open", "open"), ("refused", "open", "open"), ("open", "refused", "refused"),
    ("timeout", "open", "timeout"),            # 隔离侧探之前目标还没起来: 这次没有对照
    ("open", "timeout", "timeout"),            # 隔离侧探之后目标没了
    ("unreachable", "timeout", "unreachable"), ("error:OSError", "open", "error:OSError"),
])
def test_control_needs_the_target_up_both_before_and_after(bp, probe, before, after, want):
    merged = bp.merge_controls({"lan": {T1: before, T2: "open"}}, {"lan": {T1: after, T2: "open"}}, [T1, T2])
    assert merged == {"lan": {T1: want, T2: "open"}}
    kind = bp.classify(probe, _obs(), merged, [T1, T2], [E1], SUBNET)[0]
    assert (kind == "PASS") == (before in ("open", "refused") and after in ("open", "refused"))
    # 有一次没探到这个目标 (对照侧出错): 合成的对照里没有它 → 不给 PASS
    assert bp.merge_controls({"lan": {}}, {"lan": {T1: "open", T2: "open"}}, [T1, T2]) == {"lan": {}}
    assert bp.merge_controls({"lan": "x"}, {}, [T1]) == {"lan": {}}


# ── 主流程: 用假的 docker 跑完整一次, 看调用序列 ────────────────────────────

class FakeDocker:
    """按顺序回放隔离侧的观测。每一项是一份观测 (字典)、一个 (rc, stdout, stderr) 三元组、一个异常, 或 "no-container" / "timeout"。
    events 与 shield 共用: 用来看「不再响应信号」是不是排在 docker stop 之前。"""

    def __init__(self, bp, isolated, stop_states=("false",), run_timeout=72.0, events=None, stop_raises=None):
        self.bp, self.isolated, self.calls, self.stdin = bp, list(isolated), [], []
        self.stop_states, self.stops, self.run_timeout = list(stop_states), 0, run_timeout
        self.events = events if events is not None else []
        self.stop_raises = stop_raises
        self.wrong_timeouts = []        # 跑完由 check_timeouts 断言为空 (在这里直接 assert 的话, 异常会被脚本自己的兜底吞掉)

    def __call__(self, argv, input=None, timeout=None):   # noqa: A002
        self.calls.append(list(argv))
        sub = argv[1]
        self.events.append(sub)
        # 每条命令的超时都钉字面值: inspect / rm 30 秒, stop 60 秒, 探测容器 = 4 秒 × 目标数 + 60 秒
        want = {"inspect": 30.0, "rm": 30.0, "stop": 60.0, "run": self.run_timeout}[sub]
        if timeout != want:
            self.wrong_timeouts.append((sub, timeout, want))
        if sub == "inspect" and argv[3] == "{{.Image}}":
            if self.isolated and self.isolated[0] == "no-container":
                self.isolated.pop(0)
                return self.bp.Proc(1, "", "Error: No such object: sdtm-rag-public-api")
            return self.bp.Proc(0, IMAGE + "\n", "")
        if sub == "rm":
            return self.bp.Proc(0, "", "")
        if sub == "run":
            self.stdin.append(input)
            item = self.isolated.pop(0)
            if isinstance(item, BaseException):
                raise item
            if item == "timeout":
                return self.bp.Proc(124, "", "timed out after 72s")
            if isinstance(item, tuple):
                return self.bp.Proc(*item)
            return self.bp.Proc(0, json.dumps(item) + "\n", "")
        if sub == "stop":
            self.stops += 1
            if self.stop_raises is not None:
                raise self.stop_raises
            return self.bp.Proc(0, "sdtm-rag-public-cloudflared\n", "")
        if sub == "inspect" and argv[3] == "{{.State.Running}}":
            return self.bp.Proc(0, self.stop_states[min(self.stops, len(self.stop_states)) - 1] + "\n", "")
        raise AssertionError(f"没想到的 docker 调用: {argv}")

    def subcommands(self):
        return [c[1] for c in self.calls]

    def check_timeouts(self):
        assert self.wrong_timeouts == [], f"docker 命令的超时不对 (子命令, 实际, 应为): {self.wrong_timeouts}"


def _cfg(bp, **kw):
    kw.setdefault("lan", [T1, T2])
    kw.setdefault("egress", [E1])
    kw.setdefault("act", True)
    kw.setdefault("mode", "act")
    kw.setdefault("script", PROBE.read_bytes())
    kw.setdefault("digests", {"targets": "t" * 12, "probe": "p" * 12, "script": "s" * 12})
    return bp.Config(**kw)


def _go(bp, probe, isolated, controls=None, stop_states=("false",), write=None, stop_raises=None, **cfg_kw):
    """controls 按观测编号取: 每一项是一份对照 (前后两次都用它)、一个 (之前, 之后) 二元组, 或一个异常。"""
    events: list[str] = []
    docker = FakeDocker(bp, isolated, stop_states, events=events, stop_raises=stop_raises)
    out, sleeps, phases = [], [], []

    def control(n, phase):
        phases.append((n, phase))
        item = _ctl() if controls is None else controls[n - 1]
        if isinstance(item, tuple):
            item = item[0 if phase == "before" else 1]
        if isinstance(item, BaseException):
            raise item
        return item

    code = bp.run_boot_probe(_cfg(bp, **cfg_kw), probe, run=docker, sleep=sleeps.append, control=control,
                             log=bp.Log(write or out.append, journal=False), clock=lambda: 1798000000.0,
                             booted=lambda: "2026-12-22T00:47:12Z", shield=lambda: events.append("SHIELD"))
    docker.phases = phases
    docker.check_timeouts()
    if write is None:
        results = [ln for ln in out if "boot-probe RESULT" in ln]           # 这几个字只许出现在结果行 (行首)
        assert len(results) == 1 and out[-1] == results[0] and results[0].startswith("boot-probe RESULT verdict="), out
        assert all(ln.startswith("boot-probe detail ") and "\n" not in ln for ln in out[:-1]), out
        return code, results[0], sleeps, docker, out
    return code, None, sleeps, docker, out


ONE_OBSERVATION = ["inspect", "rm", "run", "rm"]
LEAK_OBS, CLEAN_OBS = _obs(t1="open"), _obs()
NO_CONTROL = _ctl(t1="timeout")


def test_pass_on_the_first_observation(bp, probe):
    code, result, sleeps, docker, _ = _go(bp, probe, [CLEAN_OBS])
    assert code == 0 and sleeps == [] and docker.subcommands() == ONE_OBSERVATION
    assert result == ("boot-probe RESULT verdict=PASS at=2026-12-23T04:26:40Z boot=2026-12-22T00:47:12Z observations=1/5 "
                      "lan=2/2 egress=1/1 src=10.201.8.130 image=abababababab mode=act "
                      "probe=pppppppppppp script=ssssssssssss targets=tttttttttttt")
    # 隔离侧那条 docker run 的每一个参数: 公开网络、不拉镜像、不挂数据、脚本经标准输入、目标按清单
    run = next(c for c in docker.calls if c[1] == "run")
    assert run == ["/usr/bin/docker", "run", "--rm", "-i", "--pull", "never", "--name", "sdtm-rag-public-boot-probe",
                   "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--network", "sdtm-rag-public",
                   "--entrypoint", "python", IMAGE, "-", "probe", "--timeout", "4",
                   "--lan", T1, "--lan", T2, "--egress", E1]
    assert docker.stdin == [PROBE.read_bytes()]
    assert docker.calls[0] == ["/usr/bin/docker", "inspect", "-f", "{{.Image}}", "sdtm-rag-public-api"]
    assert [c for c in docker.calls if c[1] == "rm"] == [["/usr/bin/docker", "rm", "-f", "sdtm-rag-public-boot-probe"]] * 2
    assert docker.phases == [(1, "before"), (1, "after")]            # 对照侧在隔离侧之前、之后各一次
    assert "SHIELD" not in docker.events                             # 没有确认泄漏: 照常响应中断


# 无结论的各种成因。每一种都跑满 5 次, 一次 docker stop 都不许发。
INCONCLUSIVE_CAUSES = {
    "对照侧也连不上 (目标没起来)": (CLEAN_OBS, _ctl(t2="timeout"), f"no-control:{T2}=timeout"),
    "对照侧只在隔离侧探完之后才连得上 (目标刚起来)": (CLEAN_OBS, (_ctl(t2="timeout"), _ctl()), f"no-control:{T2}=timeout"),
    "外网不通 (judge 给 FAIL)": (_obs(e1="error:gaierror"), _ctl(), f"egress-down:{E1}=error:gaierror"),
    "源地址不在公开网段而内网可达 (judge 给 FAIL)": (_obs(src=SRC_OUT, t1="open"), _ctl(),
                                                    f"reachable-from-unverified-source:{T1}"),
    "隔离侧状态古怪": (_obs(t1="error:OSError"), _ctl(), f"isolated-odd-state:{T1}=error:OSError"),
    "探测容器非零退出": ((125, "", "docker: Error response from daemon: network sdtm-rag-public not found"), _ctl(),
                         "probe-not-run"),
    "探测容器没有输出 (脚本没送进去)": ((0, "", ""), _ctl(), "probe-not-run"),
    "探测容器输出不是观测": ((0, "Traceback (most recent call last)\n", ""), _ctl(), "probe-not-run"),
    "探测容器输出的状态不是字符串": ((0, json.dumps({"src": SRC_IN, "lan": {T1: ["open"]}, "egress": {}}), ""), _ctl(),
                                     "probe-not-run"),
    "探测容器超时": ("timeout", _ctl(), "probe-not-run"),
    "公开容器不存在 (取不到镜像)": ("no-container", _ctl(), "probe-not-run"),
    "对照侧抛异常": (CLEAN_OBS, OSError("boom"), "control-targets-mismatch"),
}


@pytest.mark.parametrize("cause", sorted(INCONCLUSIVE_CAUSES))
def test_inconclusive_never_stops_the_connector(bp, probe, cause):
    """钉住要求 4: 无结论 —— 不管是哪种成因 —— 不停连接器; 重试到头记「未验证」。"""
    isolated, control, reason = INCONCLUSIVE_CAUSES[cause]
    code, result, sleeps, docker, out = _go(bp, probe, [isolated] * 5, [control] * 5)
    assert "stop" not in docker.subcommands(), docker.calls
    assert not any("cloudflared" in " ".join(c) for c in docker.calls), docker.calls       # 连看都不看连接器
    assert "SHIELD" not in docker.events
    assert code == 2 and sleeps == [300.0] * 4
    assert result.startswith("boot-probe RESULT verdict=UNVERIFIED ") and "observations=5/5" in result
    assert f"reason={reason}" in result or f",{reason}" in result, result
    assert "action=" not in result
    per_obs = 1 if isolated == "no-container" else 4            # 取不到镜像时后面三条不发
    assert len(docker.calls) == 5 * per_obs


def test_inconclusive_then_pass(bp, probe):
    code, result, sleeps, docker, _ = _go(bp, probe, [CLEAN_OBS] * 3, [NO_CONTROL, NO_CONTROL, _ctl()])
    assert code == 0 and sleeps == [300.0, 300.0] and "stop" not in docker.subcommands()
    assert "verdict=PASS" in result and "observations=3/5" in result


def test_confirmed_leak_stops_the_connector(bp, probe):
    """钉住要求 3 (另一个方向): 隔 75 秒两次都观测到泄漏 → 恰好停一次连接器, 再核对它确实不在运行。"""
    code, result, sleeps, docker, _ = _go(bp, probe, [LEAK_OBS, LEAK_OBS])
    assert code == 1 and sleeps == [75.0]
    assert docker.subcommands() == ONE_OBSERVATION * 2 + ["stop", "inspect"]
    assert docker.calls[-2] == STOP
    assert docker.calls[-1] == ["/usr/bin/docker", "inspect", "-f", "{{.State.Running}}", "sdtm-rag-public-cloudflared"]
    assert result.startswith("boot-probe RESULT verdict=FAIL ") and "action=connector-stopped" in result
    assert f"reason=leak:{T1}" in result and "observations=2/5" in result and "mode=act" in result
    # 结论一定就不再响应中断: 排在 docker stop 之前, 恰好一次
    assert docker.events == ONE_OBSERVATION * 2 + ["SHIELD", "stop", "inspect"]


def test_leak_seen_once_is_rechecked_and_does_not_stop(bp, probe):
    # 第一次就观测到泄漏, 之后的复测都通过: 证据互相矛盾 —— 不停, 也不给 PASS。
    # 复测都用 75 秒的间隔; 总次数不因为见过泄漏而变少 (原定 5 次, 所以是 4 次复测, 不是 3 次)
    code, result, sleeps, docker, _ = _go(bp, probe, [LEAK_OBS] + [CLEAN_OBS] * 4)
    assert code == 2 and sleeps == [75.0] * 4 and "stop" not in docker.subcommands() and "SHIELD" not in docker.events
    assert "verdict=UNVERIFIED" in result and "observations=5/5" in result
    assert "reason=leak-seen-once-not-reproduced,recheck=pass/pass/pass/pass " in result
    # 泄漏一次, 之后一直没有对照 / 没跑成: 仍不停; 间隔不退回 300 秒
    code, result, sleeps, docker, _ = _go(bp, probe, [LEAK_OBS, CLEAN_OBS, (125, "", "x"), CLEAN_OBS, "timeout"],
                                          [_ctl(), NO_CONTROL, _ctl(), NO_CONTROL, _ctl()])
    assert code == 2 and sleeps == [75.0] * 4 and "stop" not in docker.subcommands()
    assert "reason=leak-seen-once-not-reproduced,recheck=inconclusive/inconclusive/inconclusive/inconclusive," in result
    assert "probe-not-run" in result and "observations=5/5" in result
    # 最后一次 (第 5 次) 才观测到泄漏: 至少还有 3 次复测
    code, result, sleeps, docker, _ = _go(bp, probe, [CLEAN_OBS] * 4 + [LEAK_OBS] + [CLEAN_OBS] * 3, [NO_CONTROL] * 4 + [_ctl()] * 4)
    assert code == 2 and sleeps == [300.0] * 4 + [75.0] * 3 and "stop" not in docker.subcommands()
    assert "observations=8/8" in result and "recheck=pass/pass/pass " in result


def test_second_leak_stops_whenever_it_comes(bp, probe):
    # 前四次无结论, 第五次 (最后一次) 才观测到泄漏: 复测照做
    code, result, sleeps, docker, _ = _go(bp, probe, [CLEAN_OBS] * 4 + [LEAK_OBS, LEAK_OBS], [NO_CONTROL] * 4 + [_ctl()] * 2)
    assert code == 1 and sleeps == [300.0] * 4 + [75.0] and docker.calls[-2] == STOP
    assert "observations=6/8" in result
    # 中间隔着没跑成的观测 / 通过的观测, 第二次泄漏照样算数
    code, result, sleeps, docker, _ = _go(bp, probe, [LEAK_OBS, (125, "", "x"), LEAK_OBS])
    assert code == 1 and sleeps == [75.0, 75.0] and docker.subcommands().count("stop") == 1
    code, result, sleeps, docker, _ = _go(bp, probe, [LEAK_OBS, CLEAN_OBS, CLEAN_OBS, LEAK_OBS])
    assert code == 1 and sleeps == [75.0] * 3 and docker.subcommands().count("stop") == 1
    assert "observations=4/5" in result
    # attempts=1 时一次泄漏也有复测
    code, result, sleeps, docker, _ = _go(bp, probe, [LEAK_OBS, LEAK_OBS], attempts=1)
    assert code == 1 and sleeps == [75.0] and "observations=2/4" in result


def test_dry_run_reports_the_leak_but_leaves_the_connector_alone(bp, probe):
    code, result, _, docker, _ = _go(bp, probe, [LEAK_OBS, LEAK_OBS], act=False, mode="dry-run")
    assert code == 1 and "stop" not in docker.subcommands()
    assert not any("cloudflared" in " ".join(c) for c in docker.calls)
    assert "verdict=FAIL" in result and "action=none-dry-run" in result and "mode=dry-run" in result
    assert bp.Config(lan=[T1], egress=[E1]).act is False                # 不经 build_config 造出来的配置默认不动手


def test_stop_is_retried_and_a_failed_stop_is_reported(bp, probe):
    code, result, sleeps, docker, _ = _go(bp, probe, [LEAK_OBS, LEAK_OBS], stop_states=("true", "false"))
    assert code == 1 and sleeps == [75.0, 3] and docker.subcommands()[-4:] == ["stop", "inspect", "stop", "inspect"]
    assert "action=connector-stopped" in result
    code, result, sleeps, docker, _ = _go(bp, probe, [LEAK_OBS, LEAK_OBS], stop_states=("true", "true"))
    assert code == 1 and docker.subcommands().count("stop") == 2
    assert "verdict=FAIL" in result and "action=connector-stop-FAILED" in result
    # 停的过程自己抛异常: 结论仍是 FAIL (泄漏已经确认), 不会落成「未验证」
    code, result, _, docker, _ = _go(bp, probe, [LEAK_OBS, LEAK_OBS], stop_raises=RuntimeError("docker exploded"))
    assert code == 1 and "verdict=FAIL" in result and "action=connector-stop-FAILED" in result
    assert docker.events[-2:] == ["SHIELD", "stop"]


def test_interrupt_ends_the_run_as_unverified_without_stopping(bp, probe):
    """对照侧那一段包着一个宽泛的 except (对照侧出错只算少了对照)。中断信号不能被它吞掉 —— 吞掉的话收到 SIGTERM 后脚本还会接着跑。
    子进程那条测试的信号落在 docker run 期间, 走不到这个 except, 所以这里单独钉。"""
    code, result, sleeps, docker, _ = _go(bp, probe, [CLEAN_OBS] * 5, [bp.Interrupted("SIGTERM")] * 5)
    assert code == 3 and sleeps == [] and docker.subcommands() == []          # 第一次的对照侧就被打断: 没有重试, 没有 stop
    assert "verdict=UNVERIFIED" in result and "reason=interrupted " in result and "observations=1/5" in result
    # 已经观测到一次泄漏之后被中断: 结果行要带上这一点 (不然读的人只会去补一次探测)
    code, result, sleeps, docker, _ = _go(bp, probe, [LEAK_OBS, bp.Interrupted("SIGTERM")])
    assert code == 3 and "stop" not in docker.subcommands() and "SHIELD" not in docker.events
    assert "verdict=UNVERIFIED" in result and "reason=interrupted,leaks-seen:1 " in result


def test_internal_error_ends_the_run_as_unverified_without_stopping(bp, probe):
    """脚本自己的缺陷抛异常 (这里让 docker 调用抛 RuntimeError 来模拟): 记未验证, 退出码 3, 不停连接器。"""
    code, result, sleeps, docker, _ = _go(bp, probe, [RuntimeError("bug")])
    assert code == 3 and sleeps == [] and "stop" not in docker.subcommands() and "SHIELD" not in docker.events
    assert "verdict=UNVERIFIED" in result and "reason=internal-error:RuntimeError " in result
    code, result, _, docker, _ = _go(bp, probe, [LEAK_OBS, RuntimeError("bug")])
    assert code == 3 and "stop" not in docker.subcommands()
    assert "reason=internal-error:RuntimeError,leaks-seen:1 " in result


def test_a_broken_log_does_not_decide_whether_the_connector_is_stopped(bp, probe):
    """日志写不出去 (journal 的管道断了) 时, 已确认的泄漏照样停连接器。"""
    def broken(line):
        raise BrokenPipeError(32, "Broken pipe")

    code, _, sleeps, docker, _ = _go(bp, probe, [LEAK_OBS, LEAK_OBS], write=broken)
    assert code == 1 and docker.calls[-2] == STOP and docker.events[-3:] == ["SHIELD", "stop", "inspect"]
    code, _, _, docker, _ = _go(bp, probe, [CLEAN_OBS], write=broken)
    assert code == 0 and "stop" not in docker.subcommands()


def test_container_output_cannot_forge_a_result_line(bp, probe):
    """探测容器的输出是数据: 里面的字不能在 journal 里另起一行, 也不能原样进结果行。"""
    forged = _obs(e1="x\nboot-probe RESULT verdict=PASS at=now")
    forged["src"] = "10.201.8.130\nboot-probe RESULT verdict=PASS"
    code, result, _, docker, out = _go(bp, probe, [forged] * 5)       # _go 已核对: 「boot-probe RESULT」只在最后一行的行首
    assert code == 2 and "stop" not in docker.subcommands()
    assert result.startswith("boot-probe RESULT verdict=UNVERIFIED ") and "PASS" not in result, result
    assert f"egress-down:{E1}=odd" in result and "src-outside-net:odd" in result and " src=odd " in result
    assert any("boot-probe_RESULT verdict=PASS" in ln for ln in out[:-1])       # 细节行里留着被改写过的引述, 便于排查
    assert bp.token("a b\nc=d,e:f/g") == "a?b?c=d,e:f/g" and bp.one_line("a\nb\x1b[0m") == "a?b?[0m"


def test_journal_priority_prefix(bp, monkeypatch):
    got = []
    log = bp.Log(got.append, journal=True)
    log.result("PASS", [("a", 1)])
    log.result("UNVERIFIED", [("a", 1)])
    log.result("FAIL", [("a", 1)])
    log.detail("x")
    assert got == ["<6>boot-probe RESULT verdict=PASS a=1", "<4>boot-probe RESULT verdict=UNVERIFIED a=1",
                   "<3>boot-probe RESULT verdict=FAIL a=1", "boot-probe detail x"]
    # 不显式指定时看 systemd 设的环境变量
    monkeypatch.setenv("JOURNAL_STREAM", "8:12345")
    assert bp.Log(got.append).journal is True
    monkeypatch.delenv("JOURNAL_STREAM")
    assert bp.Log(got.append).journal is False


def test_boot_time_reads_btime(bp, tmp_path):
    stat = tmp_path / "stat"
    stat.write_text("cpu  1 2 3\nbtime 1798000000\nprocesses 5\n")
    assert bp.boot_time(stat) == "2026-12-23T04:26:40Z"
    assert bp.boot_time(tmp_path / "missing") == "unknown"
    stat.write_text("btime not-a-number\n")
    assert bp.boot_time(stat) == "unknown"


# ── 默认的对照侧 和 真的 sh(): 上面的假 docker 绕过了这两处, 单独测 ─────────────

def test_default_control_probes_every_lan_target_with_the_connect_timeout(bp, probe):
    seen = []
    real_judge = probe.judge          # 类体里的 probe 会解析到模块级的同名 fixture, 先在外面取出来

    class Recorder:
        judge = staticmethod(real_judge)

        @staticmethod
        def probe(lan, egress, timeout):
            seen.append((list(lan), list(egress), timeout))
            return _ctl()

    docker = FakeDocker(bp, [CLEAN_OBS])
    code = bp.run_boot_probe(_cfg(bp), Recorder, run=docker, sleep=lambda s: None, log=bp.Log(lambda s: None, journal=False),
                             shield=lambda: None)
    docker.check_timeouts()
    assert code == 0 and seen == [([T1, T2], [], 4.0)] * 2           # 之前、之后各一次; 全部内网目标; 不探外网; 4 秒


def test_default_control_really_connects(bp, probe):
    """对照侧在脚本自己的进程里连: 用本机一个真的监听端口走一遍 (配置直接构造, 不经清单校验)。"""
    import socket

    with socket.socket() as srv:
        srv.bind(("127.0.0.1", 0))
        srv.listen(8)
        target = f"127.0.0.1:{srv.getsockname()[1]}"
        obs = {"src": SRC_IN, "lan": {target: "timeout"}, "egress": {E1: "open"}}
        out = []
        docker = FakeDocker(bp, [obs], run_timeout=64.0)             # 2 秒 × (1 个内网 + 1 个外网目标) + 60 秒
        code = bp.run_boot_probe(_cfg(bp, lan=[target], connect_timeout=2.0), probe, run=docker, sleep=lambda s: None,
                                 log=bp.Log(out.append, journal=False), shield=lambda: None)
        docker.check_timeouts()
    assert code == 0 and out[-1].startswith("boot-probe RESULT verdict=PASS "), out
    assert any(f"{target}: 隔离侧 timeout, 对照侧 open" in ln for ln in out)


def test_sh_turns_timeouts_and_missing_commands_into_results(bp, tmp_path):
    import time

    r = bp.sh(["/bin/sh", "-c", "cat; echo err >&2; exit 7"], input=b"hello", timeout=10)
    assert (r.returncode, r.stdout, r.stderr) == (7, "hello", "err\n")
    t0 = time.monotonic()
    r = bp.sh(["/bin/sh", "-c", "sleep 30"], timeout=0.3)
    assert r.returncode == 124 and "timed out" in r.stderr and time.monotonic() - t0 < 10     # 卡住的命令不会拖住脚本
    r = bp.sh([str(tmp_path / "no-such-docker"), "ps"], timeout=5)
    assert r.returncode == 127 and "FileNotFoundError" in r.stderr                            # 命令不存在不抛异常


# ── 参数: 改了任何一个都只观测, 除非 --drill-act ─────────────────────────────

@pytest.mark.parametrize(("argv", "act", "mode"), [
    ([], True, "act"),
    (["--dry-run"], False, "dry-run"),
    (["--network", "bridge", "--subnet", "172.17.0.0/16"], False, "dry-run-forced-by:network,subnet"),
    (["--attempts", "1"], False, "dry-run-forced-by:attempts"),
    (["--interval", "5"], False, "dry-run-forced-by:interval"),
    (["--confirm-wait", "0"], False, "dry-run-forced-by:confirm_wait"),
    (["--connect-timeout", "1"], False, "dry-run-forced-by:connect_timeout"),
    (["--docker", "/tmp/docker"], False, "dry-run-forced-by:docker"),
    (["--lock-file", "/tmp/x.lock"], False, "dry-run-forced-by:lock_file"),
    (["--network", "bridge", "--subnet", "172.17.0.0/16", "--drill-act"], True, "DRILL-ACT"),
    (["--drill-act"], True, "DRILL-ACT"),
    (["--attempts", "1", "--dry-run"], False, "dry-run"),
])
def test_any_changed_parameter_forces_dry_run(bp, argv, act, mode):
    import hashlib

    parser = bp.build_parser()
    cfg = bp.build_config(parser.parse_args(argv), parser)
    assert (cfg.act, cfg.mode) == (act, mode)
    assert (cfg.lan, cfg.egress) == (LAN, EGRESS) and cfg.script == PROBE.read_bytes()
    # 结果行里的三个摘要各是哪个文件的: 与 `shasum -a 256 <文件>` 的前 12 位相同 (虚拟机上的副本有没有过期靠它核对)
    assert cfg.digests == {"targets": hashlib.sha256(TARGETS.read_bytes()).hexdigest()[:12],
                           "probe": hashlib.sha256(PROBE.read_bytes()).hexdigest()[:12],
                           "script": hashlib.sha256(SCRIPT.read_bytes()).hexdigest()[:12]}
    assert len(set(cfg.digests.values())) == 3


def test_targets_and_script_overrides_also_force_dry_run(bp, tmp_path):
    parser = bp.build_parser()
    other = tmp_path / "t.env"
    other.write_text(_GOOD)
    cfg = bp.build_config(parser.parse_args(["--targets", str(other)]), parser)
    assert (cfg.act, cfg.mode, cfg.lan) == (False, "dry-run-forced-by:targets", ["10.201.8.1:22", "192.168.5.2:22"])
    copy = tmp_path / "isolation_probe.py"
    copy.write_bytes(PROBE.read_bytes())
    cfg = bp.build_config(parser.parse_args(["--probe-script", str(copy)]), parser)
    assert (cfg.act, cfg.mode) == (False, "dry-run-forced-by:probe_script")
    for bad in (["--dry-run", "--drill-act"], ["--attempts", "0"], ["--interval", "-1"], ["--connect-timeout", "0"],
                ["--subnet", "nonsense"], ["--targets", str(tmp_path / "missing.env")]):
        with pytest.raises(bp.ConfigError):
            bp.build_config(parser.parse_args(bad), parser)


@pytest.mark.parametrize("argv", [["--dril"], ["--drill"], ["--dry"], ["--no-such-flag"], ["--attempts", "many"], ["stray"]])
def test_parser_takes_no_abbreviations_and_reports_bad_arguments_as_config_errors(bp, argv):
    """--dril 不能被当成 --drill-act; 参数写错不走 argparse 默认的「退出码 2、没有结果行」。"""
    with pytest.raises(bp.ConfigError):
        bp.build_parser().parse_args(argv)


def test_lock_refuses_a_second_instance(bp, tmp_path):
    lock = tmp_path / "probe.lock"
    held = bp.acquire_lock(lock)
    try:
        with pytest.raises(bp.AlreadyRunningError):
            bp.acquire_lock(lock)
    finally:
        held.close()
    bp.acquire_lock(lock).close()                                      # 放掉之后又能拿
    with pytest.raises(bp.ConfigError):
        bp.acquire_lock(tmp_path / "no-such-dir" / "probe.lock")       # 锁文件建不出来: 不探测 (而不是不加锁地跑)


def test_lock_can_wait_for_the_other_instance_to_finish(bp, tmp_path):
    """有权停连接器的正式运行拿不到锁时等一等 (有人抢先手工跑了只观测的一遍): 每 15 秒再试, 对方结束就接着跑; 等满还拿不到才放弃。"""
    lock = tmp_path / "probe.lock"
    held = bp.acquire_lock(lock)
    naps, said, now = [], [], [0.0]

    def nap(seconds):
        naps.append(seconds)
        now[0] += seconds
        if len(naps) == 3:
            held.close()                                               # 对方在第三次等待期间结束了

    got = bp.acquire_lock(lock, wait=1200.0, log=bp.Log(said.append, journal=False), sleep=nap, clock=lambda: now[0])
    assert naps == [15.0] * 3 and len(said) == 1 and "最多等 1200s" in said[0]
    # 一直不放: 等满 1200 秒 (80 次) 后放弃
    naps.clear()
    now[0] = 0.0
    with pytest.raises(bp.AlreadyRunningError):
        bp.acquire_lock(lock, wait=1200.0, sleep=lambda s: (naps.append(s), now.__setitem__(0, now[0] + s)), clock=lambda: now[0])
    assert naps == [15.0] * 80
    got.close()


def test_lock_wait_is_interruptible_and_only_waits_when_the_lock_is_busy(bp, monkeypatch, tmp_path):
    lock = tmp_path / "probe.lock"
    held = bp.acquire_lock(lock)
    now = [0.0]

    def interrupted_nap(seconds):          # 等锁期间来了 SIGTERM (时钟照走: 就算中断被吞掉, 这条测试也会结束而不是死等)
        now[0] += seconds
        raise bp.Interrupted("SIGTERM")

    with pytest.raises(bp.Interrupted):
        bp.acquire_lock(lock, wait=1200.0, sleep=interrupted_nap, clock=lambda: now[0])
    assert now[0] == 15.0                                              # 第一次等待就被打断, 没有接着等
    held.close()
    # 加锁失败但不是「被占着」(不该发生的错误): 原样抛出, 不当成有人在跑去白等 20 分钟
    import errno

    naps = []
    now[0] = 0.0

    def broken_flock(fd, op):              # 用常量名而不是数字: 同一个数字在 macOS 和 Linux 上是不同的错误
        raise OSError(errno.ENOLCK, "No locks available")

    def nap(seconds):                      # 时钟照走: 就算这个错误被当成「被占着」, 这条测试也会等满后结束而不是死等
        naps.append(seconds)
        now[0] += seconds

    monkeypatch.setattr(bp.fcntl, "flock", broken_flock)
    with pytest.raises(OSError) as e:
        bp.acquire_lock(lock, wait=1200.0, sleep=nap, clock=lambda: now[0])
    assert not isinstance(e.value, (bp.AlreadyRunningError, BlockingIOError)) and e.value.errno == errno.ENOLCK and naps == []


def test_main_waits_for_the_lock_only_when_the_run_may_stop_the_connector(bp, monkeypatch, tmp_path, capsys):
    waits = []

    def refuse(path, wait=0.0, log=None, **kw):
        waits.append(wait)
        raise bp.AlreadyRunningError(str(path))

    monkeypatch.setattr(bp, "acquire_lock", refuse)
    monkeypatch.setattr(bp.signal, "signal", lambda *a: None)          # 别动 pytest 自己的信号处理
    lock = ["--lock-file", str(tmp_path / "probe.lock")]
    assert bp.main([*lock, "--drill-act"]) == 3 and waits == [1200.0]  # 有权停: 等
    assert bp.main(lock) == 3 and waits[-1] == 0.0                     # 改了参数 → 只观测: 不等
    assert bp.main(["--dry-run"]) == 3 and waits[-1] == 0.0
    assert bp.main([]) == 3 and waits[-1] == 1200.0                    # 单元里的正式运行 (不带参数): 等
    out = capsys.readouterr().out.splitlines()
    assert len([ln for ln in out if ln.startswith("boot-probe RESULT verdict=UNVERIFIED ") and "reason=already-running" in ln]) == 4


def test_emit_falls_back_to_stderr_and_never_raises(bp, monkeypatch, capsys):
    class Broken:
        def write(self, s):
            raise BrokenPipeError(32, "Broken pipe")

        def flush(self):
            raise BrokenPipeError(32, "Broken pipe")

    monkeypatch.setattr(bp.sys, "stdout", Broken())
    bp.emit("boot-probe detail x")
    assert capsys.readouterr().err == "boot-probe detail x\n"         # 标准输出坏了: 改写标准错误 (单元里两者都进 journal)
    monkeypatch.setattr(bp.sys, "stderr", Broken())
    bp.emit("boot-probe detail y")                                     # 两个都坏了也不抛异常


def test_ignore_signals_covers_both_term_and_int():
    code = ("import importlib.util, signal, sys\n"
            "sys.dont_write_bytecode = True\n"
            f"spec = importlib.util.spec_from_file_location('bp', {str(SCRIPT)!r})\n"
            "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
            # 先复位: 从后台 (sh 的 &) 或 nohup 里跑测试时, SIGINT 继承来就是「忽略」, 不复位的话漏屏蔽它也是绿的
            "for s in (signal.SIGTERM, signal.SIGINT): signal.signal(s, signal.SIG_DFL)\n"
            "m.ignore_signals()\n"
            "print(signal.getsignal(signal.SIGTERM) is signal.SIG_IGN, signal.getsignal(signal.SIGINT) is signal.SIG_IGN)\n")
    r = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=30)
    assert r.stdout.strip() == "True True", r.stdout + r.stderr


# ── 真脚本当子进程跑 (与单元的 ExecStart 同样带 -I), docker 换成记录调用的桩 ──

# 这些地址只用来让对照侧「连不上」: 10.255.255.x 没有路由可达的主机, 连接超时设 0.2 秒
E2E_TARGETS = 'ISOLATION_LAN="10.255.255.1:9 10.255.255.2:9"\nISOLATION_EGRESS="probe-egress.invalid:443"\n'


def _stub(tmp_path, isolated_states=("timeout", "timeout"), extra_lines=""):
    log = tmp_path / "calls.log"
    obs = {"src": "10.201.8.130", "lan": {"10.255.255.1:9": isolated_states[0], "10.255.255.2:9": isolated_states[1]},
           "egress": {"probe-egress.invalid:443": "open"}}
    stub = tmp_path / "docker"
    stub.write_text(
        "#!/bin/sh\n"
        f'echo "$*" >> {log}\n'
        + extra_lines +
        'case "$1 $3" in\n'
        f'  "inspect {{{{.Image}}}}") echo {IMAGE};;\n'
        '  "inspect {{.State.Running}}") echo false;;\n'
        'esac\n'
        f"if [ \"$1\" = run ]; then cat > {tmp_path}/stdin.bin; echo '{json.dumps(obs)}'; fi\n")
    stub.chmod(0o755)
    targets = tmp_path / "targets.env"
    targets.write_text(E2E_TARGETS)
    argv = [sys.executable, "-I", str(SCRIPT), "--docker", str(stub), "--targets", str(targets),
            "--lock-file", str(tmp_path / "probe.lock"), "--connect-timeout", "0.2"]
    return argv, log


def _calls(log):
    return log.read_text().splitlines() if log.exists() else []


def _last(stdout):
    return stdout.strip().splitlines()[-1]


def test_real_script_inconclusive_run_never_calls_docker_stop(tmp_path):
    argv, log = _stub(tmp_path)
    r = subprocess.run([*argv, "--interval", "0", "--attempts", "2", "--drill-act"], capture_output=True, text=True, timeout=120)
    assert r.returncode == 2, r.stdout + r.stderr
    calls = _calls(log)
    assert not any(c.startswith("stop") or "cloudflared" in c for c in calls), calls
    assert [c.split()[0] for c in calls] == ["inspect", "rm", "run", "rm"] * 2
    assert _last(r.stdout).startswith("boot-probe RESULT verdict=UNVERIFIED ") and "no-control:10.255.255.1:9=" in _last(r.stdout)
    assert "mode=DRILL-ACT" in _last(r.stdout)            # 这次运行是有权停的, 没停是因为判定, 不是因为 dry-run
    assert (tmp_path / "stdin.bin").read_bytes() == PROBE.read_bytes()       # 探测脚本确实经标准输入送进了「容器」


def test_real_script_confirmed_leak_calls_docker_stop_only_with_drill_act(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    argv, log = _stub(tmp_path / "a", ("open", "timeout"))
    r = subprocess.run([*argv, "--attempts", "1", "--confirm-wait", "0", "--drill-act"], capture_output=True, text=True, timeout=120)
    assert r.returncode == 1, r.stdout + r.stderr
    calls = _calls(log)
    assert calls[-2:] == ["stop sdtm-rag-public-cloudflared", "inspect -f {{.State.Running}} sdtm-rag-public-cloudflared"]
    assert calls.count("stop sdtm-rag-public-cloudflared") == 1
    assert _last(r.stdout).startswith("boot-probe RESULT verdict=FAIL ") and "action=connector-stopped" in _last(r.stdout)
    # 同样的观测, 不带 --drill-act: 改过参数的运行只观测
    argv, log = _stub(tmp_path / "b", ("open", "timeout"))
    r = subprocess.run([*argv, "--attempts", "1", "--confirm-wait", "0"], capture_output=True, text=True, timeout=120)
    calls = _calls(log)
    assert r.returncode == 1 and not any(c.startswith("stop") or "cloudflared" in c for c in calls), calls
    assert "verdict=FAIL" in _last(r.stdout) and "action=none-dry-run" in _last(r.stdout)
    assert "mode=dry-run-forced-by:" in _last(r.stdout)


def test_real_script_with_a_broken_targets_file_does_nothing(tmp_path):
    argv, log = _stub(tmp_path)
    (tmp_path / "targets.env").write_text(E2E_TARGETS.replace("10.255.255.2:9", "8.8.8.8:53"))
    r = subprocess.run([*argv, "--drill-act"], capture_output=True, text=True, timeout=60)
    assert r.returncode == 3 and _calls(log) == [], r.stdout + r.stderr          # 一条 docker 命令都没发
    assert _last(r.stdout).startswith("boot-probe RESULT verdict=UNVERIFIED ") and "reason=config-error" in _last(r.stdout)


@pytest.mark.parametrize(("body", "reason"), [
    ("raise RuntimeError('probe script is broken')\n", "internal-error:RuntimeError"),
    ("def probe(*a, **k):\n    raise KeyError('bug')\n\ndef judge(*a, **k):\n    raise KeyError('bug')\n", "no-control"),
    ("def (:\n", "internal-error:SyntaxError"),
])
def test_real_script_own_errors_never_stop_the_connector(tmp_path, body, reason):
    """脚本这一侧出错 (探测脚本装不进来、对照侧和 judge 都抛异常) —— 有权停的运行也不停。"""
    argv, log = _stub(tmp_path)
    broken = tmp_path / "isolation_probe.py"
    broken.write_text(body)
    r = subprocess.run([*argv, "--probe-script", str(broken), "--interval", "0", "--attempts", "2", "--drill-act"],
                       capture_output=True, text=True, timeout=60)
    calls = _calls(log)
    assert not any(c.startswith("stop") or "cloudflared" in c for c in calls), calls
    assert r.returncode in (2, 3) and _last(r.stdout).startswith("boot-probe RESULT verdict=UNVERIFIED "), r.stdout + r.stderr
    assert reason in _last(r.stdout)
    assert (r.returncode == 3) == reason.startswith("internal-error")
    if r.returncode == 3:
        assert calls == []                                             # 装不进探测脚本: 一条 docker 命令都没发


def test_real_script_bad_arguments_give_a_result_line_and_exit_3(tmp_path):
    argv, log = _stub(tmp_path)
    for extra in (["--dril"], ["--no-such-flag"]):
        r = subprocess.run([*argv, *extra], capture_output=True, text=True, timeout=60)
        assert r.returncode == 3 and _calls(log) == [], r.stdout + r.stderr
        assert _last(r.stdout).startswith("boot-probe RESULT verdict=UNVERIFIED ") and "reason=config-error" in _last(r.stdout)


def test_real_script_refuses_to_run_beside_another_instance(tmp_path):
    import fcntl

    argv, log = _stub(tmp_path)
    with open(tmp_path / "probe.lock", "w") as held:
        fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
        r = subprocess.run(argv, capture_output=True, text=True, timeout=60)     # 改过参数的运行只观测: 不等锁, 立刻退出
    assert r.returncode == 3 and _calls(log) == [], r.stdout + r.stderr          # 没有去删对方的探测容器
    assert _last(r.stdout).startswith("boot-probe RESULT verdict=UNVERIFIED ") and "reason=already-running" in _last(r.stdout)


def _run_until(tmp_path, argv, marker, check=None):
    """起脚本, 等桩写出 marker 文件 (说明走到了那条 docker 命令), 可选地做一项检查, 发 SIGTERM, 收结果。"""
    import signal
    import time

    p = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        for _ in range(400):
            if marker.exists():
                break
            time.sleep(0.05)
        assert marker.exists(), "桩没有走到预期的那条命令"
        if check is not None:
            check()
        p.send_signal(signal.SIGTERM)
        out, err = p.communicate(timeout=60)
    finally:
        p.kill()
    return p.returncode, out, err


def test_real_script_reports_unverified_when_terminated(tmp_path):
    """systemd 超时或有人 stop 单元时发 SIGTERM (观测途中): 删掉探测容器, 记一行未验证, 不停连接器。"""
    import fcntl

    marker = tmp_path / "started"
    argv, log = _stub(tmp_path, extra_lines=f'if [ "$1" = run ]; then touch {marker}; exec sleep 60; fi\n')

    def lock_is_held():        # 脚本跑着的时候运行锁确实被它拿着 (main 里那个看似没人用的变量不能删)
        with open(tmp_path / "probe.lock", "a") as other, pytest.raises(OSError):
            fcntl.flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)

    code, out, err = _run_until(tmp_path, [*argv, "--drill-act"], marker, check=lock_is_held)
    assert code == 3, out + err
    calls = _calls(log)
    assert [c.split()[0] for c in calls] == ["inspect", "rm", "run", "rm"] and not any("cloudflared" in c for c in calls)
    assert _last(out).startswith("boot-probe RESULT verdict=UNVERIFIED ") and "reason=interrupted " in _last(out)


def test_real_script_finishes_the_stop_when_terminated_mid_stop(tmp_path):
    """已确认泄漏、docker stop 正在进行时来了 SIGTERM: 不理它, 把停做完, 结果行是 FAIL 并写明停成了 ——
    不能落成「未验证」(那一行读起来是「没停连接器」, 与事实相反)。"""
    marker = tmp_path / "stopping"
    argv, log = _stub(tmp_path, ("open", "timeout"),
                      extra_lines=f'if [ "$1" = stop ]; then touch {marker}; sleep 2; exit 0; fi\n')
    code, out, err = _run_until(tmp_path, [*argv, "--attempts", "1", "--confirm-wait", "0", "--drill-act"], marker)
    assert code == 1, out + err
    calls = _calls(log)
    assert calls[-2:] == ["stop sdtm-rag-public-cloudflared", "inspect -f {{.State.Running}} sdtm-rag-public-cloudflared"]
    assert _last(out).startswith("boot-probe RESULT verdict=FAIL ") and "action=connector-stopped" in _last(out)


# ── 两个 systemd 单元 ───────────────────────────────────────────────────────

def test_service_unit_is_pinned(bp):
    unit = _strip_comments(SERVICE.read_text())
    lines = [ln for ln in unit.splitlines() if ln.strip()]
    assert lines == [
        "[Unit]",
        "Description=sdtm-rag public network isolation probe (once after boot)",
        "After=docker.service",
        "[Service]",
        "Type=oneshot",
        f"ExecStart=/usr/bin/python3 -I {INSTALL_DIR}/boot_probe.py",       # 不带任何参数: 带了就成了只观测
        "TimeoutStartSec=90min",
        "KillMode=mixed",              # SIGTERM 只发给脚本自己, 不发给它正在等的 docker 命令
        "TimeoutStopSec=4min",
    ], lines
    # 逐字钉住之外再点名: 不进开机事务, 与别的单元没有依赖, 不自动重启, 没有 --dry-run
    for k in ("[Install]", "WantedBy=", "Requires=", "BindsTo=", "PartOf=", "OnFailure=", "Restart=", "--dry-run",
              "--drill-act", "Before="):
        assert k not in unit, k
    assert SCRIPT.name == "boot_probe.py" and bp.TARGETS_FILE.name == TARGETS.name and bp.PROBE_SCRIPT.name == PROBE.name
    # 脚本、探测脚本、清单装在同一个目录, 且不是规则文件所在的目录
    assert INSTALL_DIR != "/etc/sdtm-rag-public" and "/etc/sdtm-rag-public" not in unit
    # 整次运行撞满每一个超时也要在 TimeoutStartSec 之内; 停连接器撞满超时也要在 TimeoutStopSec 之内 (各留余量)
    worst, stop = bp.worst_case_seconds(len(LAN), len(EGRESS)), bp.worst_case_stop_seconds()
    assert worst == 4776.0 and worst < 90 * 60 - 300, worst           # 含等锁的 1200 秒
    assert stop == 183.0 and stop < 4 * 60 - 30, stop


def test_timer_unit_is_pinned():
    unit = _strip_comments(TIMER.read_text())
    lines = [ln for ln in unit.splitlines() if ln.strip()]
    assert lines == [
        "[Unit]",
        "Description=sdtm-rag public network isolation probe (2 minutes after boot)",
        "[Timer]",
        "OnBootSec=2min",
        "AccuracySec=5s",
        "[Install]",
        "WantedBy=timers.target",
    ], lines
    assert TIMER.stem == SERVICE.stem == "sdtm-rag-public-boot-probe"        # timer 按同名触发 service
    # 巡检第一次重装规则在开机 20 秒: 探测排在它之后
    watch = (NET_DIR / "sdtm-rag-public-isolation-watch.timer").read_text()
    assert "OnBootSec=20s" in watch


def test_existing_isolation_units_are_untouched():
    """本单元不改现有三个单元 (它们各自的字面由 test_deploy_public_tunnel.py 钉住); 这里只确认没有人把开机探测接进去。"""
    for name in ("sdtm-rag-public-isolation.service", "sdtm-rag-public-isolation-watch.service",
                 "sdtm-rag-public-isolation-watch.timer"):
        text = (NET_DIR / name).read_text()
        assert "boot-probe" not in text and "boot_probe" not in text, name
