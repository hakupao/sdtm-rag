# 部署后核对 (在 VM 内执行; 只读, 不读 env 文件): 新鲜度、各集合条数 (sqlite 以 mode=ro 打开)、三个检索开关的生效值。
for c in sdtm-rag-api sdtm-rag-public-api; do
  echo "$c freshness: $(sudo docker exec $c python -m scripts.check_index_freshness 2>&1 | head -2 | tr '\n' ' ')"
  sudo docker exec -i $c python - <<'PY'
import sqlite3
from server.config import settings as s
p = s.chroma_dir
d = sqlite3.connect(f"file:{p}/chroma.sqlite3?mode=ro", uri=True)
print("  集合:", dict(d.execute("select c.name, count(e.id) from collections c left join segments g on g.collection=c.id and g.scope='METADATA' left join embeddings e on e.segment_id=g.id group by c.name").fetchall()))
print("  开关:", {k: getattr(s, k) for k in ("domain_attribute_facts_enabled", "spec_seat_by_ask_enabled", "generic_var_usage_inject_enabled")})
PY
done
