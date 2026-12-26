# usage: run.sh port scenario tag
python3 -u mock.py $1 $2 $3 > $3.out 2>&1 & M=$!
sleep 0.7
RT_DATA=$PWD/data_$3 RT_BACKUP=$PWD/${4:-bk_$3/圓桌會議} RT_TEST=$3 RT_API=http://127.0.0.1:$1 RT_CODE=654321 RT_TOKEN=123456:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA NO_PROXY="$NO_PROXY,127.0.0.1" no_proxy="$no_proxy,127.0.0.1" RT_SELF=$PWD/t.bat DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 PATH=$PWD/fake:$PATH timeout 54 ${PWSH:-pwsh} -NoProfile -Command '$t=[IO.File]::ReadAllText($env:RT_SELF,[Text.Encoding]::UTF8); $m="#PS"+"START"; iex $t.Substring($t.IndexOf($m)+8)' > $3.log 2>&1 & P=$!
for i in $(seq 54); do sleep 1; kill -0 $M 2>/dev/null || break; kill -0 $P 2>/dev/null || break; done
kill $P $M 2>/dev/null
