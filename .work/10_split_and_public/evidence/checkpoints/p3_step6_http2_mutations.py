"""隧道第 6 步之后「连接器固定用 http2」的变异验证 (docs/RULES.md 规则 5)。跑法 (仓根):

    .venv/bin/python .work/10_split_and_public/evidence/checkpoints/p3_step6_http2_mutations.py

框架用 p3_step3.4_mutations.py 的 (磁盘 sha 前置闸 → 精确替换恰好一处 → 回读自证打上了 → 跑测试 → finally 用冻结的原始字节写回并再比 sha;
killed = 有用例失败、没有 error、打红的用例里有预登记的那条), 只换变异清单和测试文件。
H 开头的是这次新增的设置; 原有针对连接器的 T01–T10 一并重跑 (compose 文件改过, 确认它们的定位串还恰好命中一处、仍然被打红)。
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("p34_mut", HERE / "p3_step3.4_mutations.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)

TUN = base.TUN
ENV_LINE = "      TUNNEL_TRANSPORT_PROTOCOL: http2\n"
PIN = "test_tunnel_transport_protocol_pinned_to_http2"
HTTP2 = [
    # (编号, 文件, 原文, 改成, 这条变异在验什么, 应该打红的用例名子串)
    ("H01", TUN, ENV_LINE, "      TUNNEL_TRANSPORT_PROTOCOL: auto\n", "改回默认的 auto (先试 QUIC)", PIN),
    ("H02", TUN, ENV_LINE, "      TUNNEL_TRANSPORT_PROTOCOL: quic\n", "固定成 quic (这里建不起来)", PIN),
    ("H03", TUN, ENV_LINE, "", "删掉这一行 (回到默认)", PIN),
    ("H04", TUN, ENV_LINE, "      TUNNEL_PROTOCOL: http2\n", "键名写错 (cloudflared 不认, 等于没设)", PIN),
    ("H05", TUN, ENV_LINE, "      TUNNEL_TRANSPORT_PROTOCOL: HTTP2\n", "取值大小写不同", PIN),
    ("H06", TUN, 'command: ["tunnel", "--no-autoupdate", "run"]', 'command: ["tunnel", "--no-autoupdate", "--protocol", "quic", "run"]',
     "命令行另写一个 --protocol (与环境变量冲突)", PIN),
    ("H07", TUN, ENV_LINE, ENV_LINE + "      TUNNEL_TRANSPORT_PROTOCOL_OVERRIDE: quic\n", "多出一个带 PROTOCOL 的键", PIN),
    # 独立审查 (review_tunnel_http2_pin.md) 指出的两个口子: entrypoint 不受对 command 的断言约束; 同一个键写两次时 PyYAML 悄悄留后一个
    ("H08", TUN, "    restart: unless-stopped\n", '    restart: unless-stopped\n    entrypoint: ["cloudflared", "--protocol", "quic"]\n',
     "经 entrypoint 带进 --protocol", "test_tunnel_service_has_only_the_expected_keys"),
    ("H09", TUN, "    restart: unless-stopped\n", '    restart: unless-stopped\n    entrypoint: ["cloudflared", "tunnel", "--token", "x"]\n',
     "经 entrypoint 带进 --token", "test_tunnel_service_has_only_the_expected_keys"),
    ("H10", TUN, ENV_LINE, "      TUNNEL_TRANSPORT_PROTOCOL: quic\n" + ENV_LINE, "同一个键写两次, 前一份是 quic", "test_tunnel_compose_has_no_duplicate_keys"),
    ("H11", TUN, "    mem_limit: 256m\n", "    mem_limit: 256m\n    pids_limit: 0\n", "服务里多出一个没列过的键", "test_tunnel_service_has_only_the_expected_keys"),
    ("H12", TUN, "networks:\n  public:\n    name:", "x-extra: {}\nnetworks:\n  public:\n    name:", "顶层多出一个没列过的键", "test_tunnel_service_has_only_the_expected_keys"),
]
base.MUTATIONS = HTTP2 + [m for m in base.MUTATIONS if m[0].startswith("T")]
base.TESTS = ["tests/test_deploy_public_tunnel.py"]

if __name__ == "__main__":
    assert [m[0] for m in base.MUTATIONS if m[0].startswith("T")] == [f"T{i:02d}" for i in range(1, 11)], "T01–T10 没有取全"
    sys.exit(base.main())
