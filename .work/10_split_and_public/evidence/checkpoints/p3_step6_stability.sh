# 演练方案第 6 步: 连接器 up -d 之后「起稳了」的确认与元数据 / 日志计数。在 VM 内执行; 只读。日志只计数, 不输出日志行。
# 原样保留实际跑过的版本, 有两处瑕疵: 「补充」那一行的前半段是没有展开的模板字样 (只是显示问题); 「进程参数」那一行里第二次 docker top (只取 args, 没有 pid 列) 报错 Couldn't find PID field, 它的 eyJ 计数是对 0 行数出来的, 不算证据 —— 进程参数里没有 token, 依据是第一次调用打印出来的那一行本身。
c=sdtm-rag-public-cloudflared
s() { sudo docker inspect $c --format 'status={{.State.Status}} started={{.State.StartedAt}} restarts={{.RestartCount}} exit={{.State.ExitCode}} oom={{.State.OOMKilled}}'; }
echo "取样1 $(date -u +%T) $(s)"; sleep 25; echo "取样2 $(date -u +%T) $(s)"
echo "演练方案的摘要行: $(sudo docker inspect $c --format '{{.State.Status}} {{(index .NetworkSettings.Networks "sdtm-rag-public").IPAddress}} ro={{.HostConfig.ReadonlyRootfs}} cap_drop={{.HostConfig.CapDrop}} user={{.Config.User}} ports={{.NetworkSettings.Ports}}')"
echo "补充: PortBindings={{.HostConfig.PortBindings}} -> $(sudo docker inspect $c --format 'PortBindings={{.HostConfig.PortBindings}} PublishAll={{.HostConfig.PublishAllPorts}} networks={{len .NetworkSettings.Networks}} secopt={{.HostConfig.SecurityOpt}} restart={{.HostConfig.RestartPolicy.Name}} mem={{.HostConfig.Memory}} privileged={{.HostConfig.Privileged}} capadd={{.HostConfig.CapAdd}}')"
echo "挂载: $(sudo docker inspect $c --format '{{range .Mounts}}{{.Type}} {{.Source}} -> {{.Destination}} rw={{.RW}}; {{end}}')"
echo "容器的镜像引用: $(sudo docker inspect $c --format '{{.Config.Image}}')"
echo "容器的镜像 Id: $(sudo docker inspect $c --format '{{.Image}}')"
echo "本地镜像 RepoDigests: $(sudo docker image inspect cloudflare/cloudflared@sha256:55c7e3e8d89d5e8d20b75a82f3602cbf98e06db406e73e282073cfdc5a9a3af6 --format '{{.RepoDigests}} id={{.Id}} arch={{.Architecture}} user={{.Config.User}}')"
echo "cloudflared 本地镜像: [$(sudo docker images --digests --format '{{.Repository}}:{{.Tag}} {{.Digest}} {{.ID}}' | grep -i cloudflared | tr '\n' ' ')]"
I=$(sudo docker inspect $c); echo "inspect: lines=$(printf '%s\n' "$I" | wc -l) eyJ=$(printf '%s\n' "$I" | grep -c eyJ) 含 TUNNEL_TOKEN= 的行=$(printf '%s\n' "$I" | grep -c 'TUNNEL_TOKEN=')"
L=$(sudo docker logs $c 2>&1); echo "logs: lines=$(printf '%s\n' "$L" | wc -l) eyJ=$(printf '%s\n' "$L" | grep -c eyJ) 长串(>=100 个 base64 字符)=$(printf '%s\n' "$L" | grep -cE '[A-Za-z0-9+/=_-]{100,}')"
echo "进程参数: $(sudo docker top $c -eo pid,user,args | tail -n +2 | tr '\n' ';') eyJ=$(sudo docker top $c -eo args | grep -c eyJ)"
echo "公开网络里的容器: [$(sudo docker network inspect sdtm-rag-public --format '{{range .Containers}}{{.Name}}={{.IPv4Address}} {{end}}')]"
echo "compose 项目: $(sudo docker compose ls -a --format json | python3 -c "import json,sys; print([(p['Name'],p['Status'],p['ConfigFiles']) for p in json.load(sys.stdin) if 'public' in p['Name']])")"
