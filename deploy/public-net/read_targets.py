"""给部署预检 (.gitea/workflows/sdtm-rag.yml 的 deploy_public) 读隔离探测的目标清单, 解析与开机探测是同一个函数 (boot_probe.parse_targets)。

用法: python3 read_targets.py <清单文件> lan|egress  → 标准输出一行, 目标之间一个空格。
读不到、为空、缺一组、重复、夹带别的内容、目标格式不对、有控制字符或特殊换行符 → 标准输出什么都不写, 退出码 1。
不用 shell 的 `.` 读: 那会执行文件里的任何命令, 也会放过重复赋值和夹带的变量 (比如 TAG=…)。
只在 job 容器里用, 不装到虚拟机。"""
from __future__ import annotations

import sys
from pathlib import Path

sys.dont_write_bytecode = True
from boot_probe import ConfigError, parse_targets  # noqa: E402  同目录


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[1] not in ("lan", "egress"):
        print("用法: read_targets.py <清单文件> lan|egress", file=sys.stderr)
        return 1
    try:
        text = Path(argv[0]).read_bytes().decode("utf-8")   # read_text 会把 CRLF 换掉, 看不出来
        # Python 把回车、换页、U+2028 等也当换行, shell 不当: 人工演练用 shell 读同一个文件, 两边会读到不同的内容
        if any(not c.isprintable() and c not in "\n\u3000" for c in text):
            raise ConfigError("清单里有控制字符或特殊换行符")
        lan, egress = parse_targets(text)
    except (OSError, UnicodeDecodeError, ConfigError) as e:
        print(f"隔离探测的目标清单 {argv[0]} 不能用: {type(e).__name__}: {e}", file=sys.stderr)
        return 1
    print(" ".join(lan if argv[1] == "lan" else egress))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
