# 本机函数: iso <镜像> <输出前缀>; 需要先定义 vm() (经 ssh 进虚拟机跑 bash -s)。目标取自仓库清单。
iso () {
	L=$(python3 deploy/public-net/read_targets.py deploy/public-net/isolation_targets.env lan)  || return 1
	E=$(python3 deploy/public-net/read_targets.py deploy/public-net/isolation_targets.env egress)  || return 1
	for s in isolated control
	do
		{
			echo "IMG=$1"
			echo SIDE=$s
			echo "LAN='$L'"
			echo "EGRESS='$E'"
			echo "cat > /tmp/iso_probe.py <<'PYEOF'"
			cat deploy/public-net/isolation_probe.py
			echo PYEOF
			cat $R/iso_probe.sh
		} | vm > $R/$2_$s.json
	done
	python3 deploy/public-net/isolation_probe.py judge --isolated $R/$2_isolated.json --control $R/$2_control.json --isolated-net 10.201.8.0/24 > $R/$2_judge.txt
	echo "隔离判定 rc=$?"
	tail -2 $R/$2_judge.txt
	grep -c PASS $R/$2_judge.txt
}
