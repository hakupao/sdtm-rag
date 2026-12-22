# step 1.5 留出题红单 —— attempt 1 (2026-12-22): F-1 形状基本不红, 两道对照题改前就红

- **输入**: `heldout/heldout_v1.yml` (39 题, 提交 `f5877e1` 冻结), main = `f93144d` 的产品代码, 本机索引 `kb-2026.11.28`。
  命令: `.venv/bin/python .work/13_retrieval_gaps/heldout/heldout_check.py .work/13_retrieval_gaps/evidence/heldout/redlist_main_f93144d.json`
- **产物**: `evidence/heldout/redlist_main_f93144d.{txt,json}`。
- **技术判定**: 脚本跑完; 13 道 F-2 题的期望集与 spec.md 独立解析结果一致 (不一致会报错退出)。
- **业务判定**: 「每种缺口形状各写若干道题, 先跑出红单」只做成了一半。
  - F-2 形: 10/13 红, 达到目的。
  - F-1 形: 1/20 红 (h1_13)。出题时的假设「题面点了 `--` 通用变量, 规定所在的章节小节就容易被各域同名块挤掉」不成立 ——
    19 道里期望小节多数排第 1。成立的只有后半句: 20 道全部有同族重复块占名额 (每题多占 2 ~ 13 席)。
  - 对照: c_02、c_06 改前就是红的, 预判错误 (c_02 取回 8 个域的 DOMAIN 块; c_06 是 S1 给 LB 注入了 Controlled Terminology 块)。
- **没有做的事**: 没有把题改写到红为止, 没有换掉红的对照题。
- **下一 attempt 的输入**: 不重出这套题。F-1 的证据改为三路合起来看: 复现题的反事实 (`probes/p04`)、h1_13、20 题的名额占用统计;
  是否另出新题由协调方裁定 (PLAN §4 D7: 由不看实现的独立审查者出)。对照题 c_02 只作观察, c_06 随 D4。

# 同一步的另一次误判: 趟间波动的来源

- **假设**: study top5 趟间波动来自 embedding 接口返回的向量不逐位相同。
- **实验**: `evidence/eval_cached.py` 把查询向量缓存到磁盘, 两趟用同一份向量 (第二趟命中 51/51、140/140)。
- **结果**: 波动仍在 (study 3 题、CDISC 1 题)。假设不成立。固定 `PYTHONHASHSEED=0` 也仍在。
- **下一步 (已做)**: 分通道比对 (`probes/p03_variance.py`) → 只有 dense 结果跨进程不同; 对比精确计算 (`probes/p05_hnsw_exact.py`) → Chroma HNSW 近似检索漏掉精确前 30 名里的若干条, 每次进程不同。
