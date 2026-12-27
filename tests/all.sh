# 平行跑完所有模擬測試：PWSH=pwsh 路徑 bash all.sh
cd "$(dirname "$0")"; cp ../roundtable.bat t.bat; rm -rf data_* bk_* self_* upd_* *.out *.log; T=$(mktemp -d)
V=$(sed -n "s/^\$Version = '\(.*\)'/\1/p" ../src/bot.ps1)
sed "s/^\$Version = .*/\$Version = '9.9'/" ../src/bot.ps1 > $T/n.ps1; python3 ../src/build.py $T/n.ps1 upd_ok t >/dev/null
sed "s/^\$ErrorActionPreference.*/throw 'boom'/" $T/n.ps1 > $T/b.ps1; python3 ../src/build.py $T/b.ps1 upd_bad t >/dev/null
sed -i "/v9.9/!s/v[0-9.]* 執行中/v$V 執行中/; s/換回 v[0-9.]*/換回 v$V/" mock.py
i=8600; for x in cancel top each model main other sleep live1 live2 usage name copy; do i=$((i+1)); bash run.sh $i $x $x >/dev/null 2>&1 & done
printf '\211PNG' > $T/x.png; RT_PNG=$T/x.png bash run.sh 8641 usagepic usagepic >/dev/null 2>&1 &
(bash run.sh 8620 topic tp; mv tp.out tp1.out; mv tp.log tp1.log; bash run.sh 8621 topic2 tp) >/dev/null 2>&1 &
bash run2.sh 8631 uok upd_ok >/dev/null 2>&1 & bash run2.sh 8632 ubad upd_bad >/dev/null 2>&1 & wait
for f in *.out; do echo "$f OK=$(grep -c '^OK' $f) $(grep -E 'FAIL|TIMEOUT|Error' $f | tr '\n' ' ')"; done; grep -i 錯誤 *.log | head
