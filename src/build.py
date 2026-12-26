import hashlib,json,re,sys,os
# 開頭這段不能改：正在執行的舊版會接著讀新檔的同一個位置
H='''@echo off
chcp 65001 >nul
title AI Roundtable
set "RT_SELF=%~f0"
set "RT_D=%LOCALAPPDATA%\\AIRoundtable"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$t=[IO.File]::ReadAllText($env:RT_SELF,[Text.Encoding]::UTF8); $m='#PS'+'START'; iex $t.Substring($t.IndexOf($m)+8)"
if %errorlevel%==75 start "AI Roundtable" /min "%~f0" & exit
if exist "%RT_D%\\update.pending" copy /y "%RT_D%\\previous.bat" "%~f0" >nul & move /y "%RT_D%\\update.pending" "%RT_D%\\update.failed" >nul & start "AI Roundtable" /min "%~f0" & exit
pause
exit
#PSSTART
'''
src,out,notes=sys.argv[1:4]
b=open(src,encoding='utf8').read()
d=(H+b).replace('\n','\r\n').encode()
os.makedirs(out,exist_ok=True)
open(out+'/roundtable.bat','wb').write(d)
v=re.search(r"\$Version = '([\d.]+)'",b).group(1)
json.dump({'version':v,'sha256':hashlib.sha256(d).hexdigest(),'notes':notes},open(out+'/version.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
print(v,len(d))
