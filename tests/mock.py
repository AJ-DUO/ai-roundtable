import json,time,threading,sys,re
from http.server import *
log=[];ups=[];uid=[100];mid=[0];done=threading.Event()
def add(**k): uid[0]+=1; ups.append(dict(update_id=uid[0],**k))
def msg(t,u=42,age=0): add(message=dict(message_id=1,date=int(time.time())-age,text=t,chat=dict(id=u,type='private'),**{'from':dict(id=u)}))
def cb(d,m=5,u=42): add(callback_query=dict(id='c',data=d,message=dict(message_id=m),**{'from':dict(id=u)}))
class H(BaseHTTPRequestHandler):
  protocol_version='HTTP/1.1'
  def log_message(s,*a):pass
  def do_GET(s):
    d=open(sys.argv[4]+'/'+s.path.split('/')[-1].split('?')[0],'rb').read();s.send_response(200);s.send_header('Content-Length',str(len(d)));s.end_headers();s.wfile.write(d)
  def do_POST(s):
    b=s.rfile.read(int(s.headers.get('Content-Length',0)));m=s.path.split('/')[-1];r=True
    if m=='getUpdates':
      o=json.loads(b)['offset'];t=time.time()
      while time.time()-t<1:
        r=[u for u in ups if u['update_id']>=o]
        if r:break
        time.sleep(.05)
    elif m=='getMe': r=dict(username='mockbot')
    else:
      if m=='sendDocument': log.append((m,b.decode('utf8','replace')))
      else: log.append((m,json.loads(b)))
      if m=='sendMessage': mid[0]+=1; r=dict(message_id=mid[0])
    d=json.dumps(dict(ok=True,result=r)).encode();s.send_response(200);s.send_header('Content-Length',str(len(d)));s.end_headers();s.wfile.write(d)
srv=ThreadingHTTPServer(('127.0.0.1',int(sys.argv[1])),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
def wait(f,n=25):
  t=time.time()
  while time.time()-t<n:
    x=[e for e in log if f(e)]
    if x:return x[-1]
    time.sleep(.1)
  print('!! TIMEOUT',flush=True);return None
def txt(s,start=0): return lambda e:e in log[start:] and s in str(e[1].get('text','') if isinstance(e[1],dict) else e[1])
def ck(n,c): print('OK ' if c else 'FAIL',n,flush=True)
sc=sys.argv[2]
msg('999999',u=7);msg('654321')
ck('配對',wait(txt('已上線' if sc=='gone' else '配對成功')))
if sc=='main':
  n=len(log);msg('陌生人問題',u=7);cb('s:on:gpt',u=7);msg('同款掃把：甲店99元加運費60，乙店129免運，哪家划算？')
  r=wait(txt('整理，討論',n));ck('完整圓桌',r);print(r and r[1]['text'])
  ck('陌生人被忽略',not any('陌生人' in str(e) for e in log[n:]) and all(e[1].get('chat_id',42)==42 for e in log if isinstance(e[1],dict)))
  ck('粗體符號已移除',r and '**' not in r[1]['text'])
  kb=[b['callback_data'] for row in r[1]['reply_markup']['inline_keyboard'] for b in row];print(kb);i=kb[0].split(':')[1]
  ck('按鈕長度',all(len(k)<=64 for k in kb))
  n=len(log);cb('v:%s:claude'%i);ck('看原文',wait(txt('Claude 的完整回答',n)))
  cb('r:%s'%i);r=wait(txt('輪互評\n',n));ck('看互評',r);print(r and r[1]['text'][:300])
  cb('x:%s'%i);r=wait(lambda e:e[0]=='sendDocument');ck('匯出',r and '圓桌會議紀錄' in r[1])
  n=len(log);cb('m:%s'%i);ck('再議',wait(txt('討論 2 輪',n)))
  n=len(log);cb('a:%s:gemini'%i);wait(txt('要問 Gemini',n));msg('那丙店呢？');r=wait(txt('背景=True',n));ck('追問帶背景且只問一家',r and 'ChatGPT' not in r[1]['text'])
  cb('v:../../x:gpt');ck('擋下異常編號',wait(txt('找不到這場')))
elif sc=='model':
  def ed(n):
    return [e[1] for e in log[n:] if e[0]=='editMessageText']
  def go(d,s):
    n=len(log);cb(d);r=wait(lambda e:e in log[n:] and e[0]=='editMessageText' and s in json.dumps(e[1],ensure_ascii=False));return r and r[1]
  r=go('s:mo:gpt','GPT-6.3-Astra');ck('GPT 清單',r and 'Daybreak' not in str(r));print([[b['text'] for b in x] for x in r['reply_markup']['inline_keyboard']])
  ck('按鈕長度',all(len(b['callback_data'].encode())<=64 for x in r['reply_markup']['inline_keyboard'] for b in x))
  ck('選模型',go('s:pm:gpt:gpt-6.2-sol','目前：GPT-6.2-Sol'));ck('選思考',go('s:pe:gpt:xhigh','思考極高'))
  ck('擋下亂填',go('s:pm:gpt:--evil','目前：GPT-6.2-Sol'))
  r=go('s:mo:gemini','Gemini Neon');ck('Gemini 清單合併',r and str(r).count('Gemini Neon')==1 and 'Orch' not in str(r));print([[b['text'] for b in x] for x in r['reply_markup']['inline_keyboard']])
  go('s:pm:gemini:gemini-4-neon','目前：Gemini Neon');go('s:pe:gemini:xhigh','思考極高');ck('換模型修正思考',go('s:pm:gemini:gemini-4-argon','目前：Gemini Argon，思考自動'))
  go('s:pm:claude:sonnet','目前：Sonnet');go('s:pe:claude:low','思考低');r=go('s:bk:all','圓桌設定');ck('返回',r);print([[b['text'] for b in x] for x in r['reply_markup']['inline_keyboard']])
  n=len(log);msg('1+1=? 只要數字');r=wait(txt('整理，討論',n),40);ck('用所選模型開會',r and 'claude-sonnet' in r[1]['text']);print(r and r[1]['text'][-260:])
elif sc=='top':
  def go(d,s):
    n=len(log);cb(d);r=wait(lambda e:e in log[n:] and e[0]=='editMessageText' and s in json.dumps(e[1],ensure_ascii=False));return r and r[1]
  B=lambda r:[[b['text'] for b in x] for x in r['reply_markup']['inline_keyboard']]
  ck('沒有可恢復',go('s:pv:all','還沒有可以恢復'))
  go('s:pm:gpt:gpt-6.2-sol','目前：GPT-6.2-Sol');go('s:pe:gpt:medium','思考中');go('s:pm:claude:haiku','目前：Haiku')
  r=go('s:tp:all','已全部調到最高');t=str(B(r));ck('全部最高','6.3-Astra・最高' in t and 'Opus・最高' in t and 'Neon・極高' in t);print(B(r))
  go('s:tp:all','已全部調到最高')
  t=str(B(go('s:pv:all','已恢復')));ck('恢復','6.2-Sol・中' in t and 'Haiku・自動' in t and '自動・自動' in t)
  t=str(B(go('s:pv:all','已恢復')));ck('再按換回','Astra・最高' in t);go('s:pv:all','已恢復')
  n=len(log);msg('/max 1+1=? 只要數字');r=wait(txt('整理，討論',n),30);ck('單題最高',r and 'GPT-6.3-Astra，思考最高' in r[1]['text'] and 'opus' in r[1]['text']);print(r and r[1]['text'][-230:])
  n=len(log);msg('/settings');r=wait(txt('圓桌設定',n));t=str(B(r[1]));ck('自動恢復','6.2-Sol・中' in t and 'Haiku' in t)
  t=str(B(go('s:au:all','已全部改成自動')));ck('全部自動',t.count('自動・自動')==3)
elif sc=='sleep':
  n=len(log);msg('/sleep',age=600);ck('舊指令不執行',wait(txt('我沒有執行',n)));ck('沒有睡',not any('5 秒後睡眠' in str(e) for e in log[n:]))
  n=len(log);msg('/sleep');ck('睡眠通知',wait(txt('5 秒後睡眠',n)))
  if 'nosleep' in sys.argv: ck('失敗有說明',wait(txt('沒有成功睡眠',n)))
  else: ck('喚醒通知',wait(txt('筆電醒了',n)))
  n=len(log);msg('陌生 /sleep',u=7);msg('/sleep',u=7);time.sleep(2);ck('陌生人不能讓筆電睡',len(log)==n)
  msg('/status');ck('喚醒後正常',wait(txt('執行中',n)))
elif sc=='upd':
  r=wait(txt('有新版 v9.9'));ck('主動通知新版',r);d=r[1]['reply_markup']['inline_keyboard'][0]
  n=len(log);cb(d[0]['callback_data'],u=7);time.sleep(1.5);ck('陌生人不能更新',not any('下載新版' in str(e) for e in log[n:]))
  cb(d[0]['callback_data']);k=sys.argv[4]
  if k=='upd_ok':
    ck('更新成功',wait(txt('已更新到 v9.9',n)));n2=len(log);msg('/update');ck('已是最新',wait(txt('已經是最新版 v9.9',n2)));msg('/status');ck('更新後正常',wait(txt('v9.9 執行中',n2)));ck('只更新一次',str(log).count('正在重新啟動')==1)
  if k=='upd_bad': ck('自動換回',wait(txt('已自動換回 v1.6',n)));msg('/status');ck('換回後正常',wait(txt('v1.6 執行中',n)))
  if k=='upd_hash': ck('擋下不完整',wait(txt('下載不完整',n)));msg('/status');ck('繼續執行',wait(txt('v1.6 執行中',n)))
  if k=='upd_head': ck('擋下啟動方式不同',wait(txt('需要手動下載',n)))
elif sc=='cancel':
  n=len(log);msg('/max');r=wait(txt('請輸入問題',n));b=r[1]['reply_markup']['inline_keyboard'][0][0];cb(b['callback_data']);ck('按鈕取消',wait(txt('已取消',n)))
  n=len(log);msg('/each');wait(txt('請輸入問題',n));msg('/cancel');ck('指令取消',wait(txt('已取消',n)))
  n=len(log);msg('/cancel');ck('沒有可取消',wait(txt('沒有需要取消',n)))
  n=len(log);msg('1+1=? 只要數字');r=wait(txt('整理，討論',n));ck('取消後照原設定',r and '思考最高' not in r[1]['text'] and '模型自動，思考自動' in r[1]['text'])
  n=len(log);msg('/settings');r=wait(txt('圓桌設定',n));print(r[1]['text']);print([[b['text'] for b in x] for x in r[1]['reply_markup']['inline_keyboard']])
elif sc=='each':
  n=len(log);msg('/each 長文 貓狗哪個好養？30字');r=wait(txt('Gemini：出席',n));ck('各自回答不總結',r and '整理，討論' not in str(log[n:]));kb=[b for x in r[1]['reply_markup']['inline_keyboard'] for b in x];b=[b for b in kb if '請他們互評' in b['text']];ck('有互評按鈕',b)
  ck('三家都在',all(x in str(log[n:]) for x in ['🟢 ChatGPT','🟠 Claude','🔵 Gemini']))
  n=len(log);cb(b[0]['callback_data']);ck('事後互評總結',wait(txt('討論 1 輪',n)))
  n=len(log);msg('/each');ck('先指令再問',wait(txt('請輸入問題',n)));msg('1+1？');r=wait(txt('Gemini：出席',n));ck('單次各自',r and '整理，討論' not in r[1]['text'])
  n=len(log);msg('2+2？');ck('下一題恢復圓桌',wait(txt('整理，討論',n)))
elif sc=='gone':
  ck('下架改自動',wait(txt('已經不在官方清單')))
else:
  n=len(log);cb('s:wy:gemini');cb('s:on:gemini');cb('s:on:gemini');msg('/status');r=wait(txt('執行中',n));ck('狀態',r);print(r and r[1]['text'])
  r=[e for e in log[n:] if e[0]=='editMessageText'];ck('設定切換',len(r)==3)
  n=len(log);msg('舊問題',age=4000);r=wait(txt('分鐘前傳的',n));ck('過期先詢問',r);d=r[1]['reply_markup']['inline_keyboard'][0][1]['callback_data'];cb(d);ck('略過',wait(txt('已略過',n)));cb(d.replace(':n',':y'));ck('不會重複開會',wait(txt('已經處理過',n)))
  n=len(log);cb('s:fl:all');msg('額度題 長文');r=wait(txt('缺席',n));ck('一家額度用完仍繼續',r);print(r and r[1]['text'][-200:])
  ck('長文有分段',len([e for e in log[n:] if e[0]=='sendMessage'])>=3 and all(len(e[1].get('text',''))<=4096 for e in log if isinstance(e[1],dict)))
  n=len(log);msg('@claude 只回答：測試');r=wait(txt('Claude：出席',n));ck('單獨詢問',r and 'Gemini' not in r[1]['text']);print(r and r[1]['text'])
  n=len(log);add(message=dict(message_id=1,date=int(time.time()),chat=dict(id=42,type='private'),**{'from':dict(id=42)}));ck('圖片提示',wait(txt('只看得懂文字',n)))
