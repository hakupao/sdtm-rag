"""检索缺口 F-2 留出题的常设闸 (离线部分) —— 两条检索闸看不见事实段 (retrieval-only, recall 按文件算),
这里补上: 对题集里只靠事实段就能判的三种题, 逐题跑 `answerer.resolve` 并用机械规则判定。

不检索、不调 embedding。题集与规则: eval/heldout_gaps/ (v1 = 实现者出题, v2 = 独立出题人盲出)。
"""
from __future__ import annotations

from pathlib import Path

import pytest

from eval.heldout_gaps import check as hc
from server.config import settings
from server.main import maybe_build_answerer

pytestmark = pytest.mark.skipif(
    not settings.meta_path.exists() or not (settings.kb_root / "domains").is_dir(),
    reason="需要 data/meta/meta.yaml 与 KB submodule")

SETS = Path(hc.__file__).resolve().parent
ITEMS = [(name, it) for name in ("heldout_v1.yml", "heldout_v2.yml")
         for it in hc.load_items(SETS / name) if it["kind"] in hc.OFFLINE_KINDS]


@pytest.fixture(scope="module")
def answerer():
    return maybe_build_answerer(settings)


@pytest.fixture(scope="module")
def answerer_off():
    return maybe_build_answerer(settings.model_copy(update={"domain_attribute_facts_enabled": False}))


def _facts(ans, question):
    f = ans.resolve(question)
    return "" if f is None else f.text_block


def test_the_offline_part_is_not_empty():
    """抽取端下限: 题集读空或 kind 改名时, 下面的参数化会变成 0 条而全绿。"""
    kinds = [it["kind"] for _n, it in ITEMS]
    assert kinds.count("attr_filter") == 23      # v1 13 道 + v2 10 道
    assert kinds.count("no_attr_table") == 8
    assert kinds.count("facts_tokens") == 1


@pytest.mark.parametrize("name, item", ITEMS, ids=[f"{n.split('.')[0]}:{it['id']}" for n, it in ITEMS])
def test_heldout_item_is_green_from_facts_alone(answerer, name, item):
    green, detail = hc.check(item, [], _facts(answerer, item["question"]))
    assert green, f"{item['id']} ({item['question']}): {detail}"


def test_attr_filter_items_are_red_with_the_lever_off(answerer_off):
    """另一个方向: 关掉开关, 属性筛选题在事实段上必须全红 —— 否则上面那条绿不是开关带来的。"""
    reds = [it["id"] for _n, it in ITEMS if it["kind"] == "attr_filter"
            and not hc.check(it, [], _facts(answerer_off, it["question"]))[0]]
    assert len(reds) == 23
