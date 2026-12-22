# P1 step 1.6b — A 重写历史推送 GitHub (2026-11-25) — PASS

用户确认 (两仓都公开; A 仍推重写版; B 内网信息接受公开)。推送前 verifier (security-reviewer) GO-with-conditions。
- 追平: monorepo `c2d396b..main` 无新提交
- `git push --force-with-lease=refs/heads/main:36c54d9… GH main` → `36c54d9...ebf0c8a (forced update)`; 10 个 tag 各自带 lease 原地强更 (C3)
- 核对: GH main = ebf0c8a; 10 tag SHA 与 a_rewritten_v2 一致; release v1.0/v1.1/v1.4 isDraft=false, 资产名+大小与推送前记录逐一相同; `curl -sI https://sdtm-pedia.pages.dev/zh/` → 200 (Pages 面板构建记录未核, web/ 内容未变)
- C1: monorepo `origin`/`gitea` push URL 均设 `no_push`
- **未做 (按 C2 推迟)**: Gitea `bojiang/sdtm-pedia` 强推 — 待 B 仓接管部署后
- 已知局限: GitHub 上旧提交 (含 192.168.100.24/28/32、bojiang.local) 在 GC 前仍可按 SHA 访问; 彻底清除需 GitHub 支持

## 切换部署前置 (预检 2026-11-25)
- `/opt/sdtm-rag/.env` 25 个键中只有 `SDTM_RAG_DOGFOOD_LOG_OVERRIDE` 的值含旧绝对路径 (只列键名, 未读值)。切 B 镜像 (/app) 前: `cp -a /opt/sdtm-rag/.env /opt/sdtm-rag/.env.bak-20261125`, 再只替换该行前缀 `/Volumes/DevSSD/Project/sdtm-pedia/sdtm-rag/` → `/app/` (sed, 不打印); 回滚旧镜像时还原 .env.bak。
  - 补记 2026-12-22: 上一行末尾「回滚旧镜像时还原 .env.bak」这一步不再适用 —— 那份备份 (`.env.bak-20261125`) 经主人同意已于 2026-12-22 删除 (协调方转达; 写这条补记的会话没有去部署机上看)。原句保留不改。
