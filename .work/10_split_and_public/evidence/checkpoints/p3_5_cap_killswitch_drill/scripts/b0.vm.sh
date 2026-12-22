F=/opt/sdtm-rag-public/.env; B=$F.before-killswitch-drill
if sudo test -e $B; then echo "备份=已存在，停下，不要覆盖"; exit 1; fi
sudo cp -p $F $B && sudo cmp -s $F $B && echo "备份=可用" || echo "备份=不可用"
