# 只读: 用不含访客内容的行校准公开容器日志的格式 (健康检查行 / 启动行 / 启动时的设置行里按键名取的几个数字)
set -u
C=sdtm-rag-public-api
echo "[T] $(date -u +%FT%TZ)"
echo "== 行数 / 首末行时间 =="
docker logs --timestamps $C 2>&1 | awk 'NR==1{a=substr($1,1,19)} {b=substr($1,1,19)} END{print NR, a, b}'
echo "== 健康检查行样例 (cat -v) =="
docker logs --timestamps $C 2>&1 | grep -m1 'GET /api/health' | cat -v | cut -c1-200
echo "== 启动行样例 =="
docker logs --timestamps $C 2>&1 | grep -m1 'Application startup complete' | cat -v | cut -c1-200
docker logs --timestamps $C 2>&1 | grep -m1 's1_vi_section_map' | cat -v | cut -c1-240
echo "== quota_settings 行: 只按键名取非密钥的数值 =="
docker logs --timestamps $C 2>&1 | grep -m1 'quota_settings' | sed 's/\x1b\[[0-9;]*m//g' | grep -oE '\b(free_tier_disabled|quota_enabled|quota_free_per_day|quota_free_per_ip_day|quota_site_cap_usd|quota_byok_side_budget_usd|quota_rate_per_min|quota_rate_burst|quota_ip_rate_per_min|quota_ip_rate_burst|quota_retention_days|quota_inflight_per_ip|quota_free_web_enabled|quota_reservation_ttl_s|flag_file_max_bytes|visitor_secret)=[A-Za-z0-9_.]+' | sort
echo "== 容器内模型档位 (只读环境变量里的模型类键名; 不读 env 文件) =="
docker logs --timestamps $C 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -cE '\] (startup|ready|config)'
