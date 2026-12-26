# 模擬 .bat 開頭的重新啟動和換回舊版邏輯: port tag source
D=$PWD/data_$2; cp t.bat self_$2.bat; mkdir -p $D
python3 -u mock.py $1 upd $2 $3 > $2.out 2>&1 & M=$!; sleep 0.7
export RT_DATA=$D RT_BACKUP=$PWD/bk_$2/圓桌會議 RT_TEST=$2 RT_API=http://127.0.0.1:$1 RT_UPD=http://127.0.0.1:$1/ RT_CODE=654321 RT_TOKEN=123456:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA NO_PROXY="$NO_PROXY,127.0.0.1" no_proxy="$no_proxy,127.0.0.1" RT_SELF=$PWD/self_$2.bat DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 PATH=$PWD/fake:$PATH
for i in 1 2 3; do timeout 25 ${PWSH:-pwsh} -NoProfile -Command '$t=[IO.File]::ReadAllText($env:RT_SELF,[Text.Encoding]::UTF8); $m="#PS"+"START"; iex $t.Substring($t.IndexOf($m)+8)' >> $2.log 2>&1; c=$?; echo "exit $c" >> $2.log
 [ $c = 75 ] && continue; [ -f $D/update.pending ] && { cp $D/previous.bat $RT_SELF; mv $D/update.pending $D/update.failed; continue; }; break; done
kill $M 2>/dev/null; true
