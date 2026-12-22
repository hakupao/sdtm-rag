"""转调: 判定实现已收进仓内的 eval/heldout_gaps/check.py (2026-12-22 第二段; 本仓只留一份实现)。
冻结时的原版见提交 f5877e1 (v1 判定) 与 45e7bb9 (加 chunk_id_any / no_attr_table 两种 kind)。
用法不变: .venv/bin/python .work/13_retrieval_gaps/heldout/heldout_check.py <输出.json> [--set <题集.yml>] [--sim <模块路径>:<工厂函数>]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from eval.heldout_gaps.check import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
