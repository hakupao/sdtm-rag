"""公开站: 虚拟机开机后的隔离效果探测。只用标准库; 装在虚拟机上, 由 sdtm-rag-public-boot-probe.timer 每次开机触发一次。

做的事: 在公开网络里起一个一次性容器跑 isolation_probe.py 的 probe (隔离侧), 在虚拟机本机用同一批内网目标再跑一遍 (对照侧),
然后给结论。结论只有三种, 最后一行固定以 `boot-probe RESULT verdict=` 开头:

  PASS        通过。判据就是 isolation_probe.py 的 judge 给 PASS (与部署预检同一个定义), 且两侧观测的目标恰好是清单里那些。
  FAIL        确认泄漏: 隔离侧的源地址在公开网段里, 清单里至少一个内网目标是 open / refused, 并且同一次运行里
              又观测到一次 (第一次之后每隔 CONFIRM_WAIT 秒复测, 至少 RECHECKS 次)。这时停掉隧道连接器 (公开站下线),
              与巡检「规则装不上就停连接器」同一个立场。结果行的 action= 写明停的结果。
  UNVERIFIED  未验证。除上面两种之外的一切: 对照侧也连不上、外网不通、源地址不在公开网段、探测容器没跑成、清单文件有问题、
              脚本自己出错或被中断、只观测到一次泄漏而复测没有再现。**不停连接器。** 无结论时隔 INTERVAL 秒重试, 共 ATTEMPTS 次。

为什么不直接用 judge 的退出码决定停不停: judge 的 FAIL 里除了「隔离侧连得上内网」, 还有「外网目标不是 open」(开机时 DNS 或
外网没起来就会这样) 和「源地址不在公开网段但内网可达」(这份观测不是在公开网络里取的)。后两种不是隔离失效的证据。

停连接器的调用点全文件只有一处 (run_boot_probe 末尾, leaks 到了 LEAKS_TO_STOP 之后)。走到那里时结论已定:
先不再响应 SIGTERM / SIGINT, 把停的动作做完、把结果行写出去, 不会因为中途被打断而把「已确认泄漏」记成未验证。

退出码: 0 = PASS, 1 = FAIL, 2 = UNVERIFIED, 3 = 清单 / 参数有问题、另一个实例一直在跑、被中断或脚本自己出错
(结果行同样是 UNVERIFIED)。
任何与默认值不同的参数都会让这次运行只观测、不停连接器, 除非另加 --drill-act (演练「真的停」时才用)。
设计、装机、卸载见 docs/design/DESIGN_boot_isolation_probe.md。
"""
from __future__ import annotations

import argparse
import contextlib
import datetime
import fcntl
import hashlib
import importlib.util
import ipaddress
import json
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True   # 不在装机目录里留 __pycache__

# 与 deploy/container/compose.public.yml、compose.tunnel.yml 是同一组事实 (tests/test_boot_isolation_probe.py 逐处核对)
NETWORK = "sdtm-rag-public"
SUBNET = "10.201.8.0/24"
GATEWAY = "10.201.8.1"
API_CONTAINER = "sdtm-rag-public-api"
CONNECTOR = "sdtm-rag-public-cloudflared"
PROBE_CONTAINER = "sdtm-rag-public-boot-probe"
DOCKER = "/usr/bin/docker"
HARDENING = ("--cap-drop", "ALL", "--security-opt", "no-new-privileges")

ATTEMPTS = 5           # 无结论时一共观测几次
INTERVAL = 300.0       # 两次之间隔多少秒
CONFIRM_WAIT = 75.0    # 观测到泄漏后隔多少秒复测 (长过巡检的一分钟周期: 规则只是一时不在的话, 巡检已经装回)
RECHECKS = 3           # 第一次观测到泄漏之后至少再测几次; 见过泄漏之后的观测都用 CONFIRM_WAIT 的间隔, 不再用 INTERVAL
LEAKS_TO_STOP = 2      # 同一次运行里观测到几次泄漏才停连接器
CONNECT_TIMEOUT = 4.0  # 每个目标的连接超时, 与 isolation_probe.py 的默认值相同
CMD_TIMEOUT = 30.0     # docker inspect / rm 的超时
STOP_TIMEOUT = 60.0    # docker stop 的超时
RUN_SLACK = 60.0       # 探测容器在各目标的连接超时之外再给多少秒 (起容器、域名解析)

LOCK_FILE = Path("/run/sdtm-rag-public-boot-probe.lock")   # 同一时刻只许一个实例 (探测容器的名字是固定的)
LOCK_WAIT = 1200.0     # 有权停连接器的运行拿不到锁时最多等多少秒 (只观测的运行不等, 直接退出)
LOCK_POLL = 15.0       # 等锁时隔多少秒再试一次

HERE = Path(__file__).resolve().parent
TARGETS_FILE = HERE / "isolation_targets.env"
PROBE_SCRIPT = HERE / "isolation_probe.py"

PASS, LEAK, INCONCLUSIVE = "PASS", "LEAK", "INCONCLUSIVE"
LEAK_STATES = ("open", "refused")          # 包到了对方; 与 isolation_probe.REACHABLE 相同 (测试两边各钉字面)
BLOCKED_STATES = ("timeout", "unreachable")

_ASSIGN = re.compile(r'(ISOLATION_LAN|ISOLATION_EGRESS)="([^"]*)"')
_TARGET = re.compile(r"([A-Za-z0-9.\-]+):([0-9]{1,5})")
_IMAGE_ID = re.compile(r"sha256:[0-9a-f]{64}")
_RFC1918 = tuple(ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))


class ConfigError(Exception):
    """清单文件或参数有问题: 不探测, 不停连接器。"""


class ProbeError(Exception):
    """这一次没观测成 (docker 没起来、公开容器不在、探测容器没跑成、输出不对): 算无结论。"""


class AlreadyRunningError(Exception):
    """另一个实例正拿着锁: 这一次不探测。"""


class Interrupted(BaseException):
    """收到 SIGTERM / SIGINT (systemd 超时或有人 stop 了单元)。继承 BaseException: 不被「对照侧出错」那类宽泛的 except 吞掉。"""


class Proc:
    def __init__(self, returncode: int, stdout: str = "", stderr: str = ""):
        self.returncode, self.stdout, self.stderr = returncode, stdout, stderr


class Config:
    def __init__(self, **kw):
        self.lan = kw["lan"]
        self.egress = kw["egress"]
        self.network = kw.get("network", NETWORK)
        self.subnet = kw.get("subnet", SUBNET)
        self.docker = kw.get("docker", DOCKER)
        self.attempts = kw.get("attempts", ATTEMPTS)
        self.interval = kw.get("interval", INTERVAL)
        self.confirm_wait = kw.get("confirm_wait", CONFIRM_WAIT)
        self.rechecks = kw.get("rechecks", RECHECKS)
        self.connect_timeout = kw.get("connect_timeout", CONNECT_TIMEOUT)
        self.act = kw.get("act", False)            # 默认不动手: 只有 build_config 在「没有任何改动的参数」时才给 True
        self.mode = kw.get("mode", "dry-run")
        self.script = kw.get("script", b"")        # isolation_probe.py 的原始字节, 经标准输入送进容器
        self.digests = kw.get("digests", {})


def sh(argv: list[str], input: bytes | None = None, timeout: float = CMD_TIMEOUT) -> Proc:   # noqa: A002
    """跑一条命令。超时、命令不存在都变成一个非零的结果, 不抛异常。"""
    try:
        r = subprocess.run(argv, input=input, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return Proc(124, "", f"timed out after {timeout:g}s")
    except OSError as e:
        return Proc(127, "", f"{type(e).__name__}: {e}")
    return Proc(r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace"))


def one_line(text: object, limit: int = 300) -> str:
    """日志里的一段: 控制字符 (含换行) 换成 ?, 截到 limit。容器的输出不能在 journal 里另起一行冒充结果行。"""
    return "".join(c if c.isprintable() else "?" for c in str(text))[:limit]


def token(value: object, limit: int = 60) -> str:
    """结果行里 key=value 的值: 不含空格和控制字符。"""
    return re.sub(r"[^A-Za-z0-9:._/,=\-]", "?", str(value))[:limit]


_STATE = re.compile(r"open|refused|timeout|unreachable|error:[A-Za-z]{1,40}")


def state_token(value: object) -> str:
    """结果行里引用一个状态: 只照写探测脚本会产生的那几种写法, 其余一律写 odd (容器的输出不原样进结果行)。"""
    return value if isinstance(value, str) and _STATE.fullmatch(value) else "missing" if value is None else "odd"


def addr_token(value: object) -> str:
    try:
        return str(ipaddress.ip_address(str(value)))
    except ValueError:
        return "odd"


def in_net(addr: object, net: str) -> bool:
    try:
        return ipaddress.ip_address(str(addr)) in ipaddress.ip_network(net)
    except ValueError:
        return False


# ── 清单 ──────────────────────────────────────────────────────────────────

def parse_targets(text: str, subnet: str = SUBNET) -> tuple[list[str], list[str]]:
    """isolation_targets.env → (内网目标, 外网目标)。格式和取值都从严: 不合规就报 ConfigError, 不猜。

    内网目标必须是 RFC1918 的 IPv4 字面量, 且不在公开子网里 (网关除外): 公网地址、域名、同一子网里的其他容器
    从隔离侧本来就连得上, 混进这一栏会被当成泄漏而停掉连接器。"""
    found: dict[str, list[str]] = {}
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip()
        if not line or line.startswith("#"):
            continue
        m = _ASSIGN.fullmatch(line)
        if not m:
            raise ConfigError(f"清单第 {n} 行既不是顶格的注释也不是 ISOLATION_LAN / ISOLATION_EGRESS 的赋值")
        if m.group(1) in found:
            raise ConfigError(f"清单里 {m.group(1)} 出现了两次")
        found[m.group(1)] = m.group(2).split(" ")
    for key in ("ISOLATION_LAN", "ISOLATION_EGRESS"):
        if key not in found:
            raise ConfigError(f"清单里没有 {key}")
    lan, egress = found["ISOLATION_LAN"], found["ISOLATION_EGRESS"]
    for t in lan + egress:
        m = _TARGET.fullmatch(t)
        if not m or not 1 <= int(m.group(2)) <= 65535:
            raise ConfigError(f"目标须写成 host:port (目标之间一个空格), 收到 {t!r}")
    if len(set(lan)) != len(lan) or len(set(egress)) != len(egress):
        raise ConfigError("清单里有重复的目标")
    for t in lan:
        host = t.rpartition(":")[0]
        try:
            ip = ipaddress.IPv4Address(host)
        except ValueError:
            raise ConfigError(f"内网目标必须是 IPv4 字面量: {t}") from None
        if not any(ip in net for net in _RFC1918):
            raise ConfigError(f"内网目标不在 RFC1918 私有网段里: {t}")
        if in_net(host, subnet) and ip != ipaddress.IPv4Address(GATEWAY):
            raise ConfigError(f"内网目标在公开子网 {subnet} 里 (只许写网关 {GATEWAY}): {t}")
    for t in egress:
        host = t.rpartition(":")[0]
        try:
            ipaddress.ip_address(host)
        except ValueError:
            continue
        raise ConfigError(f"外网目标必须是域名: {t}")
    return lan, egress


# ── 判定 ──────────────────────────────────────────────────────────────────

def leaked(isolated: dict, lan: list[str], subnet: str) -> list[str]:
    """清单里隔离侧确实连上了的内网目标。

    只认: 源地址在公开网段里 (不在就说明这份观测不是在公开网络里取的, 不算证据) + 清单里的目标 (观测里多出来的不看)
    + 状态恰好是 open / refused。与对照侧、外网目标都无关。"""
    if not in_net(isolated.get("src"), subnet):
        return []
    states = isolated.get("lan")
    if not isinstance(states, dict):
        return []
    return [t for t in lan if states.get(t) in LEAK_STATES]


def classify(probe_mod, isolated: dict, control: dict, lan: list[str], egress: list[str],
             subnet: str) -> tuple[str, list[str], list[str]]:
    """一次观测 → (类别, 原因码, judge 的逐条说明)。类别: LEAK / PASS / INCONCLUSIVE。"""
    hit = leaked(isolated, lan, subnet)          # 先算泄漏: judge 出什么岔子都不该让泄漏的证据丢掉
    try:
        verdict, lines = probe_mod.judge(isolated, control, isolated_net=subnet)
    except Exception as e:   # noqa: BLE001
        verdict, lines = "ERROR", [f"judge 出错: {type(e).__name__}: {e}"]
    if hit:
        return LEAK, [f"leak:{token(t)}" for t in hit], lines
    iso_lan, ctl_lan, iso_egress = isolated.get("lan") or {}, control.get("lan") or {}, isolated.get("egress") or {}
    reasons = []
    if not in_net(isolated.get("src"), subnet):
        reasons.append(f"src-outside-net:{addr_token(isolated.get('src'))}")
    if set(iso_lan) != set(lan) or set(iso_egress) != set(egress):
        reasons.append("isolated-targets-mismatch")
    if set(ctl_lan) != set(lan):
        reasons.append("control-targets-mismatch")
    for t in lan:
        iso, ctl = iso_lan.get(t), ctl_lan.get(t)
        if iso in LEAK_STATES:            # 只在源地址不在公开网段时走到这里
            reasons.append(f"reachable-from-unverified-source:{token(t)}")
        elif iso not in BLOCKED_STATES:
            reasons.append(f"isolated-odd-state:{token(t)}={state_token(iso)}")
        elif ctl not in LEAK_STATES:
            reasons.append(f"no-control:{token(t)}={state_token(ctl)}")
    for t in egress:
        if iso_egress.get(t) != "open":
            reasons.append(f"egress-down:{token(t)}={state_token(iso_egress.get(t))}")
    if verdict == "PASS" and not reasons:
        return PASS, [], lines
    return INCONCLUSIVE, reasons or [f"judge-{token(verdict)}"], lines


def merge_controls(before: dict, after: dict, lan: list[str]) -> dict:
    """对照侧在隔离侧之前、之后各探一次, 合成一份: 一个目标两次都可达才算有对照。

    开机时目标是陆续起来的。只在隔离侧之后探对照的话, 隔离侧探的时候目标还没起来 (timeout)、几十秒后对照侧探的时候它刚好
    起来了 (open), 会得出「隔离侧被挡、对照侧可达」—— 那次 timeout 其实证明不了隔离。两次里有一次不可达就取不可达的那个状态。"""
    a, b = before.get("lan"), after.get("lan")
    a, b = a if isinstance(a, dict) else {}, b if isinstance(b, dict) else {}
    out = {}
    for t in lan:
        if t in a and t in b:
            out[t] = a[t] if a[t] not in LEAK_STATES else b[t]
    return {"lan": out}


# ── 观测 ──────────────────────────────────────────────────────────────────

def parse_observation(stdout: str) -> dict:
    lines = stdout.strip().splitlines()
    if not lines:      # docker run 漏了 -i 时脚本没送进去: 退出码 0 但没有输出
        raise ProbeError("探测容器没有输出")
    try:
        obs = json.loads(lines[-1])
    except ValueError:
        raise ProbeError("探测容器输出的最后一行不是 JSON") from None
    if not (isinstance(obs, dict) and isinstance(obs.get("src"), str) and isinstance(obs.get("lan"), dict)
            and isinstance(obs.get("egress"), dict)):
        raise ProbeError("探测容器的输出不是一份观测")
    for side in ("lan", "egress"):       # 状态必须是字符串: 别的类型 judge 处理不了, 也不该被当成任何一种状态
        if not all(isinstance(k, str) and isinstance(v, str) for k, v in obs[side].items()):
            raise ProbeError(f"探测容器的输出里 {side} 的状态不是字符串")
    return obs


def observe_isolated(cfg: Config, run) -> tuple[dict, str]:
    """隔离侧: 公开网络里的一次性容器 (不挂数据、不带 env 文件), 镜像取公开容器正在用的那个, 不拉取。返回 (观测, 镜像 ID)。"""
    r = run([cfg.docker, "inspect", "-f", "{{.Image}}", API_CONTAINER], timeout=CMD_TIMEOUT)
    image = r.stdout.strip()
    if r.returncode != 0 or not _IMAGE_ID.fullmatch(image):
        raise ProbeError(f"取不到公开容器 {API_CONTAINER} 的镜像 (docker inspect rc={r.returncode}): {one_line(r.stderr.strip(), 120)}")
    targets = [x for t in cfg.lan for x in ("--lan", t)] + [x for t in cfg.egress for x in ("--egress", t)]
    limit = cfg.connect_timeout * (len(cfg.lan) + len(cfg.egress)) + RUN_SLACK
    run([cfg.docker, "rm", "-f", PROBE_CONTAINER], timeout=CMD_TIMEOUT)          # 上次被中断时留下的同名容器
    try:
        r = run([cfg.docker, "run", "--rm", "-i", "--pull", "never", "--name", PROBE_CONTAINER, *HARDENING,
                 "--network", cfg.network, "--entrypoint", "python", image, "-", "probe",
                 "--timeout", f"{cfg.connect_timeout:g}", *targets], input=cfg.script, timeout=limit)
    finally:
        run([cfg.docker, "rm", "-f", PROBE_CONTAINER], timeout=CMD_TIMEOUT)      # 超时被杀的只是 docker 客户端, 容器要另删
    if r.returncode != 0:
        raise ProbeError(f"探测容器 rc={r.returncode}: {one_line(r.stderr.strip()[-200:], 200)}")
    return parse_observation(r.stdout), image


def stop_connector(cfg: Config, run, sleep, log) -> str:
    """停连接器, 再核对它确实不在运行; 第一次没停掉就隔 3 秒再来一次。"""
    for i in range(2):
        r = run([cfg.docker, "stop", CONNECTOR], timeout=STOP_TIMEOUT)
        s = run([cfg.docker, "inspect", "-f", "{{.State.Running}}", CONNECTOR], timeout=CMD_TIMEOUT)
        running = s.stdout.strip()
        log.detail(f"docker stop {CONNECTOR} rc={r.returncode}; 之后 State.Running={one_line(running, 20) or '?'} "
                   f"(inspect rc={s.returncode}) {one_line((r.stderr or s.stderr).strip(), 120)}")
        if s.returncode == 0 and running == "false":
            return "connector-stopped"
        if i == 0:
            sleep(3)
    return "connector-stop-FAILED"


# ── 日志 ──────────────────────────────────────────────────────────────────

class Log:
    """细节行以 `boot-probe detail` 开头, 结果行以 `boot-probe RESULT` 开头 (整次运行恰好一行, 永远是最后一行)。
    标准输出接着 journal 时 (systemd 设了 JOURNAL_STREAM) 结果行带优先级前缀: PASS = info, UNVERIFIED = warning, FAIL = err。"""

    def __init__(self, write=None, journal: bool | None = None):
        self.write = write or emit
        self.journal = bool(os.environ.get("JOURNAL_STREAM")) if journal is None else journal

    def _put(self, line: str) -> None:
        with contextlib.suppress(Exception):   # 日志写不出去不能决定停不停连接器
            self.write(line)

    def detail(self, msg: str) -> None:
        # 细节行里引述到的 "boot-probe RESULT" 改写掉: 这几个字在整次运行的输出里只出现在结果行
        self._put("boot-probe detail " + one_line(msg).replace("boot-probe RESULT", "boot-probe_RESULT"))

    def result(self, verdict: str, fields: list[tuple[str, object]]) -> None:
        prefix = {"PASS": "<6>", "UNVERIFIED": "<4>", "FAIL": "<3>"}[verdict] if self.journal else ""
        self._put(prefix + f"boot-probe RESULT verdict={verdict} " + " ".join(f"{k}={token(v, 400)}" for k, v in fields))


def emit(line: str) -> None:
    """写一行到标准输出; 标准输出坏了改写标准错误 (两者在单元里都进 journal)。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            print(line, file=stream, flush=True)
            return
        except (OSError, ValueError):
            continue


def utc(ts: float) -> str:
    # 不用 datetime.UTC: 它要 Python 3.11, 虚拟机的 python3 版本没有核实过
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")  # noqa: UP017


def boot_time(stat_path: Path = Path("/proc/stat")) -> str:
    try:
        for line in stat_path.read_text().splitlines():
            if line.startswith("btime "):
                return utc(float(line.split()[1]))
    except (OSError, ValueError, IndexError):
        pass
    return "unknown"


# ── 主流程 ────────────────────────────────────────────────────────────────

def ignore_signals() -> None:
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, signal.SIG_IGN)


def run_boot_probe(cfg: Config, probe_mod, run=sh, sleep=time.sleep, control=None, log: Log | None = None,
                   clock=time.time, booted=boot_time, shield=ignore_signals) -> int:
    """跑完整一次 (观测 → 判定 → 重试 / 复测 → 必要时停连接器 → 写结果行), 返回退出码。"""
    log = log or Log()
    control = control or (lambda n, phase: probe_mod.probe(cfg.lan, [], cfg.connect_timeout))
    leaks, n, budget = 0, 0, cfg.attempts
    reasons: list[str] = []
    rechecks: list[str] = []          # 第一次泄漏之后各次复测的类别
    src, image = "none", "none"

    def finish(verdict: str, code: int, extra: list[tuple[str, object]]) -> int:
        log.result(verdict, [("at", utc(clock())), ("boot", booted()), ("observations", f"{n}/{budget}"), *extra,
                             ("src", src), ("image", image.replace("sha256:", "")[:12]), ("mode", cfg.mode),
                             *[(k, v) for k, v in sorted(cfg.digests.items())]])
        return code

    def control_side(phase: str) -> dict:
        try:
            return control(n, phase)
        except Exception as e:   # noqa: BLE001 — 对照侧出错只让这一次少了对照, 不该让整次运行中断
            log.detail(f"#{n} 对照侧 ({phase}) 没跑成: {type(e).__name__}: {e}")
            return {"lan": {}}

    def seen() -> list[str]:          # 中断 / 出错时也要让结果行带上「之前观测到过泄漏」
        return [f"leaks-seen:{leaks}"] if leaks else []

    log.detail(f"开始: 内网目标 {len(cfg.lan)} 个, 外网目标 {len(cfg.egress)} 个, 网络 {cfg.network} ({cfg.subnet}), "
               f"无结论时最多观测 {cfg.attempts} 次、间隔 {cfg.interval:g}s; 观测到泄漏后每 {cfg.confirm_wait:g}s 复测、"
               f"至少 {cfg.rechecks} 次; mode={cfg.mode}")
    try:
        while n < budget:
            n += 1
            try:
                before = control_side("before")
                isolated, image = observe_isolated(cfg, run)
                src = addr_token(isolated.get("src"))
                ctl = merge_controls(before, control_side("after"), cfg.lan)
                kind, reasons, lines = classify(probe_mod, isolated, ctl, cfg.lan, cfg.egress, cfg.subnet)
            except ProbeError as e:
                kind, reasons, lines = INCONCLUSIVE, ["probe-not-run"], [f"没观测成: {e}"]
            for ln in lines:
                log.detail(f"#{n} {ln}")
            log.detail(f"#{n} => {kind} {' '.join(reasons)}")
            if kind == LEAK:
                leaks += 1
                if leaks >= LEAKS_TO_STOP:
                    shield()     # 结论已定 (确认泄漏): 从这里起不再响应 SIGTERM / SIGINT, 把停的动作和结果行做完
                    break
                # 见过泄漏之后: 剩下的观测都用 confirm_wait 的间隔, 且至少还有 rechecks 次 (总次数只增不减)
                budget = max(budget, n + cfg.rechecks)
            elif leaks:
                rechecks.append(kind)         # 复测没有再现 (通过、无结论、没跑成): 记下来, 接着把剩下的复测做完
            elif kind == PASS:
                return finish("PASS", 0, [("lan", f"{len(cfg.lan)}/{len(cfg.lan)}"),
                                          ("egress", f"{len(cfg.egress)}/{len(cfg.egress)}")])
            if n < budget:
                wait = cfg.confirm_wait if leaks else cfg.interval
                log.detail(f"#{n} 之后等 {wait:g}s 再观测")
                sleep(wait)
    except Interrupted as e:
        log.detail(f"被 {e} 中断, 没有停连接器")
        return finish("UNVERIFIED", 3, [("reason", ",".join(["interrupted", *seen()]))])
    except Exception as e:   # noqa: BLE001 — 脚本自己出错不等于隔离失效: 记未验证, 不停连接器
        log.detail(f"脚本出错, 没有停连接器: {type(e).__name__}: {e}")
        return finish("UNVERIFIED", 3, [("reason", ",".join([f"internal-error:{type(e).__name__}", *seen()]))])

    if leaks >= LEAKS_TO_STOP:
        if cfg.act:
            try:
                action = stop_connector(cfg, run, sleep, log)       # ← 全文件唯一会停连接器的地方
            except Exception as e:   # noqa: BLE001 — 停的过程出错: 结论仍是 FAIL, 写明没能确认停掉
                log.detail(f"停连接器的过程出错: {type(e).__name__}: {e}")
                action = "connector-stop-FAILED"
        else:
            action = "none-dry-run"
        return finish("FAIL", 1, [("action", action), ("reason", ",".join(reasons))])
    if leaks:        # 只观测到一次泄漏, 复测都没有再现: 证据互相矛盾或不足, 不停, 也不给 PASS, 留给人查
        reasons = ["leak-seen-once-not-reproduced", "recheck=" + "/".join(k.lower() for k in rechecks), *reasons]
    return finish("UNVERIFIED", 2, [("reason", ",".join(reasons) or "unknown")])


def worst_case_seconds(lan: int, egress: int, attempts: int = ATTEMPTS, interval: float = INTERVAL,
                       confirm_wait: float = CONFIRM_WAIT, connect_timeout: float = CONNECT_TIMEOUT,
                       rechecks: int = RECHECKS) -> float:
    """整次运行最长要多久 (等锁等满, 每条命令都撞满超时, 最后一次才观测到泄漏)。单元的 TimeoutStartSec 必须比它大 (测试核对)。"""
    one = CMD_TIMEOUT * 3 + connect_timeout * (lan + egress) + RUN_SLACK + 2 * connect_timeout * lan
    return (LOCK_WAIT + (attempts + rechecks) * one + (attempts - 1) * interval + rechecks * confirm_wait
            + worst_case_stop_seconds())


def worst_case_stop_seconds() -> float:
    """停连接器最长要多久。单元的 TimeoutStopSec 必须比它大: 停的过程中不响应 SIGTERM, 超过了会被 SIGKILL。"""
    return 2 * (STOP_TIMEOUT + CMD_TIMEOUT) + 3


def acquire_lock(path: Path, wait: float = 0.0, log: Log | None = None, sleep=time.sleep, clock=time.monotonic):
    """拿运行锁, 返回打开着的文件 —— 调用方要一直留着它, 文件一关锁就没了 (进程结束时自动释放)。

    拿不到说明另一个实例在跑: 探测容器的名字是固定的, 两个实例会互相删掉对方的容器。wait > 0 时隔 LOCK_POLL 秒再试,
    最多等 wait 秒: 有权停连接器的正式运行用它 —— 开机后有人抢先手工跑了一遍只观测的, 正式运行不该就此放弃这次开机。
    锁文件在 /run 下 (只有 root 能写; 重启自然清掉), 以追加方式打开: 没有就建, 有就原样打开。"""
    try:
        handle = open(path, "a")   # noqa: SIM115 — 要一直开着到进程结束
    except OSError as e:
        raise ConfigError(f"打不开锁文件 {path}: {type(e).__name__}: {e}") from None
    deadline, told = clock() + wait, False
    while True:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            return handle
        except BlockingIOError:      # 被别的实例占着; 别的错误 (不该发生) 不当成「有人在跑」去白等
            if clock() >= deadline:
                handle.close()
                raise AlreadyRunningError(str(path)) from None
        if log is not None and not told:
            log.detail(f"另一个实例正在跑 (锁 {path}); 最多等 {wait:g}s, 每 {LOCK_POLL:g}s 再试")
            told = True
        sleep(LOCK_POLL)


def load_module(path: Path):
    spec = importlib.util.spec_from_file_location("isolation_probe", str(path))
    if spec is None or spec.loader is None:
        raise ConfigError(f"装不进探测脚本 {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _Parser(argparse.ArgumentParser):
    def error(self, message):   # 默认是退出码 2 且没有结果行, 与「2 = UNVERIFIED」相撞
        raise ConfigError(f"参数不对: {message}")


def build_parser() -> argparse.ArgumentParser:
    # allow_abbrev=False: 不许 --dril 这样的前缀被当成 --drill-act
    ap = _Parser(description="公开站开机后的隔离效果探测 (不带参数 = 正式运行, 确认泄漏时会停连接器)", allow_abbrev=False)
    ap.add_argument("--dry-run", action="store_true", help="只观测和记录, 不停连接器")
    ap.add_argument("--drill-act", action="store_true",
                    help="演练用: 即使改了下面的参数也真的停连接器 (不加它, 改了任何参数的运行都只观测)")
    ap.add_argument("--targets", type=Path, default=TARGETS_FILE, help="目标清单文件")
    ap.add_argument("--probe-script", type=Path, default=PROBE_SCRIPT, help="isolation_probe.py 的位置")
    ap.add_argument("--docker", default=DOCKER)
    ap.add_argument("--network", default=NETWORK, help="隔离侧容器所在的 docker 网络")
    ap.add_argument("--subnet", default=SUBNET, help="隔离侧源地址必须落在的网段")
    ap.add_argument("--attempts", type=int, default=ATTEMPTS)
    ap.add_argument("--interval", type=float, default=INTERVAL)
    ap.add_argument("--confirm-wait", type=float, default=CONFIRM_WAIT)
    ap.add_argument("--connect-timeout", type=float, default=CONNECT_TIMEOUT)
    ap.add_argument("--lock-file", type=Path, default=LOCK_FILE, help="运行锁的位置")
    return ap


def build_config(args: argparse.Namespace, parser: argparse.ArgumentParser) -> Config:
    changed = sorted(k for k, v in vars(args).items()
                     if k not in ("dry_run", "drill_act") and v != parser.get_default(k))
    if args.drill_act and args.dry_run:
        raise ConfigError("--dry-run 和 --drill-act 不能同时给")
    if args.attempts < 1 or args.interval < 0 or args.confirm_wait < 0 or args.connect_timeout <= 0:
        raise ConfigError("--attempts 至少 1; --interval / --confirm-wait 不能为负; --connect-timeout 必须大于 0")
    try:
        ipaddress.ip_network(args.subnet)
    except ValueError:
        raise ConfigError(f"--subnet 不是一个网段: {args.subnet!r}") from None
    try:
        raw, script = args.targets.read_bytes(), args.probe_script.read_bytes()
        own = Path(__file__).resolve().read_bytes()
        text = raw.decode("utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise ConfigError(f"读不到清单或探测脚本: {type(e).__name__}: {e}") from None
    lan, egress = parse_targets(text, args.subnet)
    if args.dry_run:
        act, mode = False, "dry-run"
    elif args.drill_act:
        act, mode = True, "DRILL-ACT"
    elif changed:
        act, mode = False, "dry-run-forced-by:" + ",".join(changed)
    else:
        act, mode = True, "act"
    sha = lambda b: hashlib.sha256(b).hexdigest()[:12]   # noqa: E731
    return Config(lan=lan, egress=egress, network=args.network, subnet=args.subnet, docker=args.docker,
                  attempts=args.attempts, interval=args.interval, confirm_wait=args.confirm_wait,
                  connect_timeout=args.connect_timeout, act=act, mode=mode, script=script,
                  digests={"targets": sha(raw), "probe": sha(script), "script": sha(own)})


def _interrupt(signum, frame):   # noqa: ARG001
    raise Interrupted(signal.Signals(signum).name)


def main(argv: list[str] | None = None) -> int:
    log = Log()

    def unverified(reason: str, detail: str) -> int:
        log.detail(detail)
        log.result("UNVERIFIED", [("at", utc(time.time())), ("boot", boot_time()), ("reason", reason)])
        return 3

    signal.signal(signal.SIGTERM, _interrupt)
    signal.signal(signal.SIGINT, _interrupt)
    try:
        parser = build_parser()
        args = parser.parse_args(argv)
        cfg = build_config(args, parser)
        probe_mod = load_module(args.probe_script)
        # 锁要一直拿到进程结束: 这个变量不能删 (文件对象一被回收, 锁就没了)。只观测的运行不等锁
        lock = acquire_lock(args.lock_file, wait=LOCK_WAIT if cfg.act else 0.0, log=log)   # noqa: F841
        return run_boot_probe(cfg, probe_mod, log=log)
    except ConfigError as e:
        return unverified("config-error", f"清单或参数有问题, 没有探测: {e}")
    except AlreadyRunningError as e:
        return unverified("already-running", f"另一个实例一直在跑 (锁 {e}), 这一次不探测")
    except Interrupted as e:
        return unverified("interrupted", f"被 {e} 中断")
    except Exception as e:   # noqa: BLE001 — 脚本自己出错不等于隔离失效: 记未验证, 不停连接器
        return unverified(f"internal-error:{type(e).__name__}", f"脚本出错: {type(e).__name__}: {e}")


if __name__ == "__main__":
    sys.exit(main())
