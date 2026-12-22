# P4 (在 VM 内执行): 两个线上容器里三个新开关的生效值 —— 只输出这三个布尔值。
for c in sdtm-rag-api sdtm-rag-public-api; do
  echo "$c: $(sudo docker exec $c python -c "
from server.config import settings
print({k: getattr(settings, k) for k in ('domain_attribute_facts_enabled', 'spec_seat_by_ask_enabled', 'generic_var_usage_inject_enabled')})") | 服务进程环境里这三个键出现 $(sudo docker exec $c sh -c "tr '\0' '\n' < /proc/1/environ | grep -cE '^SDTM_RAG_(DOMAIN_ATTRIBUTE_FACTS|SPEC_SEAT_BY_ASK|GENERIC_VAR_USAGE_INJECT)_ENABLED='" ) 次"
done
