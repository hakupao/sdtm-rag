# 本机这一侧的两个函数 (在 zsh / bash 里 source; 先设 MINI=<mini 主机>, 主机名见 deploy/README.md「公开实例与隧道」)。
# VMS: 把标准输入里的脚本送进虚拟机执行。带管道、分号、重定向的命令一律走它, 不写在 ssh 命令行后面 (那样后半截会落在 mini 上执行)。
# VMPUT: 把标准输入原样写成虚拟机里的一个文件 (root 属主; tee 的重定向在虚拟机里做)。
VMS()   { ssh "$MINI" 'export PATH=/opt/homebrew/bin:$PATH LIMA_HOME=/Volumes/DevSSD/lima; limactl shell deploy -- bash -s'; }
VMPUT() { ssh "$MINI" "export PATH=/opt/homebrew/bin:\$PATH LIMA_HOME=/Volumes/DevSSD/lima; limactl shell deploy -- sudo tee $1" > /dev/null; }
