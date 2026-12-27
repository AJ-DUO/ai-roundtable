import os
import json,time,threading,sys,re
from http.server import *
reject=[0];polls=[0];multi=[0];log=[];ups=[];uid=[100];mid=[0];done=threading.Event()
def add(**k): uid[0]+=1; ups.append(dict(update_id=uid[0],**k))
def msg(t,u=42,age=0): add(message=dict(message_id=1,date=int(time.time())-age,text=t,chat=dict(id=u,type='private'),**{'from':dict(id=u)}))
def cb(d,m=5,u=42,mt=''): add(callback_query=dict(id='c',data=d,message=dict(message_id=m,text=mt),**{'from':dict(id=u)}))
class H(BaseHTTPRequestHandler):
  protocol_version='HTTP/1.1'
  def log_message(s,*a):pass
  def do_GET(s):
    d=open(sys.argv[4]+'/'+s.path.split('/')[-1].split('?')[0],'rb').read();s.send_response(200);s.send_header('Content-Length',str(len(d)));s.end_headers();s.wfile.write(d)
  def do_POST(s):
    b=s.rfile.read(int(s.headers.get('Content-Length',0)));m=s.path.split('/')[-1];r=True
    if m=='getUpdates':
      o=json.loads(b)['offset'];t=time.time();polls[0]+=1;multi[0]=max(multi[0],polls[0])
      while time.time()-t<1:
        r=[u for u in ups if u['update_id']>=o]
        if r:break
        time.sleep(.05)
      polls[0]-=1
    elif m=='getMe': r=dict(username='mockbot')
    else:
      if m in('sendDocument','sendPhoto'): log.append((m,b.decode('utf8','replace')))
      else: log.append((m,json.loads(b)))
      if m=='sendMessage': mid[0]+=1; r=dict(message_id=mid[0])
    d=json.dumps(dict(ok=False,error_code=400) if reject[0] and m=='sendMessage' and b'copy_text' in b else dict(ok=True,result=r)).encode();s.send_response(200);s.send_header('Content-Length',str(len(d)));s.end_headers();s.wfile.write(d)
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
if sc=='topic2': uid[0]=100000
else: msg('999999',u=7);msg('654321')
ck('配對',wait(txt('已上線' if sc in('gone','topic2') else '配對成功')))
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
  ck('選模型',go('s:pm:gpt:gpt-6.2-sol','目前：GPT-6.2-Sol'));ck('選思考',go('s:pe:gpt:xhigh','思考：極高'))
  ck('擋下亂填',go('s:pm:gpt:--evil','目前：GPT-6.2-Sol'))
  r=go('s:mo:gemini','Gemini Neon');ck('Gemini 清單合併',r and str(r).count('Gemini Neon')==1 and 'Orch' not in str(r));print([[b['text'] for b in x] for x in r['reply_markup']['inline_keyboard']])
  go('s:pm:gemini:gemini-4-neon','目前：Gemini Neon');go('s:pe:gemini:xhigh','思考：極高');ck('換模型修正思考',go('s:pm:gemini:gemini-4-argon','目前：Gemini Argon，思考：自動'))
  go('s:pm:claude:sonnet','目前：Sonnet');go('s:pe:claude:low','思考：低');r=go('s:bk:all','圓桌設定');ck('返回',r);print([[b['text'] for b in x] for x in r['reply_markup']['inline_keyboard']])
  n=len(log);msg('1+1=? 只要數字');r=wait(txt('整理，討論',n),40);ck('用所選模型開會',r and 'claude-sonnet' in r[1]['text']);print(r and r[1]['text'][-260:])
elif sc=='top':
  def go(d,s):
    n=len(log);cb(d);r=wait(lambda e:e in log[n:] and e[0]=='editMessageText' and s in json.dumps(e[1],ensure_ascii=False));return r and r[1]
  B=lambda r:[[b['text'] for b in x] for x in r['reply_markup']['inline_keyboard']]
  ck('沒有可恢復',go('s:pv:all','還沒有可以恢復'))
  go('s:pm:gpt:gpt-6.2-sol','目前：GPT-6.2-Sol');go('s:pe:gpt:medium','思考：中');go('s:pm:claude:haiku','目前：Haiku')
  r=go('s:tp:all','已全部調到最高');t=str(B(r));ck('全部最高','6.3-Astra・最高' in t and 'Opus・最高' in t and 'Neon・極高' in t);print(B(r))
  go('s:tp:all','已全部調到最高')
  t=str(B(go('s:pv:all','已恢復')));ck('恢復','6.2-Sol・中' in t and 'Haiku・自動' in t and '自動・自動' in t)
  t=str(B(go('s:pv:all','已恢復')));ck('再按換回','Astra・最高' in t);go('s:pv:all','已恢復')
  n=len(log);msg('/max 1+1=? 只要數字');r=wait(txt('整理，討論',n),30);ck('單題最高',r and 'GPT-6.3-Astra，思考：最高' in r[1]['text'] and 'opus' in r[1]['text']);print(r and r[1]['text'][-230:])
  n=len(log);msg('/settings');r=wait(txt('圓桌設定',n));t=str(B(r[1]));ck('自動恢復','6.2-Sol・中' in t and 'Haiku' in t)
  t=str(B(go('s:au:all','已全部改成自動')));ck('全部自動',t.count('自動・自動')==3)
elif sc=='sleep':
  n=len(log);msg('/sleep',age=600);ck('舊指令不執行',wait(txt('我沒有執行',n)));ck('沒有睡',not any('5 秒後睡眠' in str(e) for e in log[n:]))
  n=len(log);msg('/sleep');ck('睡眠通知',wait(txt('5 秒後睡眠',n)))
  if 'nosleep' in sys.argv: ck('失敗有說明',wait(txt('沒有成功睡眠',n)))
  else: ck('喚醒通知',wait(txt('筆電醒了',n)))
  n=len(log);msg('陌生 /sleep',u=7);msg('/sleep',u=7);time.sleep(2);ck('陌生人不能讓筆電睡',len(log)==n)
  if 'nosleep' not in sys.argv:
    w=wait(txt('筆電醒了',0))[1]['text'];print(w);ck('到齊招呼',('老闆' in w or 'BOSS' in w) and '請假' not in w and '沒有人' not in w)
    n=len(log);msg('醒了嗎',age=4000);time.sleep(1.5);ck('舊招呼不問開會',len(log)==n)
  msg('/status');ck('喚醒後正常',wait(txt('執行中',n)))
elif sc=='upd':
  r=wait(txt('有新版 v9.9'));ck('主動通知新版',r);d=r[1]['reply_markup']['inline_keyboard'][0]
  n=len(log);cb(d[0]['callback_data'],u=7);time.sleep(1.5);ck('陌生人不能更新',not any('下載新版' in str(e) for e in log[n:]))
  cb(d[0]['callback_data']);k=sys.argv[4]
  if k=='upd_ok':
    ck('更新成功',wait(txt('已更新到 v9.9',n)));n2=len(log);msg('/update');ck('已是最新',wait(txt('已經是最新版 v9.9',n2)));msg('/status');ck('更新後正常',wait(txt('v9.9 執行中',n2)));ck('只更新一次',str(log).count('正在重新啟動')==1)
  if k=='upd_bad': ck('自動換回',wait(txt('已自動換回 v2.8',n)));msg('/status');ck('換回後正常',wait(txt('v2.8 執行中',n)))
  if k=='upd_hash': ck('擋下不完整',wait(txt('下載不完整',n)));msg('/status');ck('繼續執行',wait(txt('v2.8 執行中',n)))
  if k=='upd_head': ck('擋下啟動方式不同',wait(txt('需要手動下載',n)))
elif sc=='cancel':
  n=len(log);msg('連結題第一行很長很長很長很長很長很長很長很長很長很長\n第二行不要出現');r=wait(lambda e:e in log[n:] and '📋' in str(e[1].get('text','')));t=r[1]['text'];print(t[:160]);ck('標題只留一行','第二行' not in t and len(t.split('\n')[0])<=28)
  L=[x for x in r[1].get('entities',[])];u=t.encode('utf-16-le');ck('連結可點',L and all(u[x['offset']*2:(x['offset']+x['length'])*2].decode('utf-16-le')=='統聯' and x['url'].endswith('/a_(b)') for x in L) and '](' not in t);ck('標題符號','## ' not in t and '◆ 建議' in t);msg('/new')
  n=len(log);msg('圓桌，醒了嗎？');r=wait(txt('👋 醒著',n));ck('招呼不開會',r and '已收件' not in str(log[n:]))
  cb('s:on:gemini');time.sleep(1);n=len(log);msg('在嗎');r=wait(txt('Gemini 今天請假',n));ck('缺席照實說',r);print(r and r[1]['text']);cb('s:on:gemini')
  n=len(log);msg('他昨天醒了嗎？查一下新聞');ck('一般問題照常開會',wait(txt('整理，討論',n)));n=len(log);msg('/new');wait(txt('開新話題',n))
  n=len(log);msg('/max');r=wait(txt('請輸入問題',n));b=r[1]['reply_markup']['inline_keyboard'][0][0];cb(b['callback_data']);ck('按鈕取消',wait(txt('已取消',n)))
  n=len(log);msg('/each');wait(txt('請輸入問題',n));msg('/cancel');ck('指令取消',wait(txt('已取消',n)))
  n=len(log);msg('/cancel');ck('沒有可取消',wait(txt('沒有需要取消',n)))
  n=len(log);msg('1+1=? 只要數字');r=wait(txt('整理，討論',n));ck('取消後照原設定',r and '思考：最高' not in r[1]['text'] and '模型自動，思考：自動' in r[1]['text'])
  n=len(log);msg('/settings');r=wait(txt('圓桌設定',n));print(r[1]['text']);print([[b['text'] for b in x] for x in r[1]['reply_markup']['inline_keyboard']])
elif sc in('live1','live2'):
  def P():
    try: return [json.loads(l) for l in open('data_%s/prompts.txt'%sys.argv[3])]
    except FileNotFoundError: return []
  def new():
    n=len(log);msg('/new');wait(txt('開新話題',n))
  def rep(n): return lambda e:e in log[n:] and '📋' in str(e[1].get('text',''))
  if sc=='live1':
    n=len(log);msg('慢題蘋果');r=wait(txt('已收件',n));ck('有停止按鈕','w:stop' in str(r));msg('補充香蕉');msg('補充橘子');r=wait(txt('要怎麼處理',n));time.sleep(1.5);cb('w:join',u=7);time.sleep(.5);ck('陌生人不能操作','已併入' not in str(log[n:]));cb('w:join')
    r=wait(rep(n),30);ck('併入重問',r and '第 1 題' in r[1]['text'] and '補充：補充香蕉\n補充橘子' in P()[-1][1]);ck('只出一份結論',sum(rep(n)(e) for e in log)==1)
    new();n=len(log);msg('慢題二');wait(txt('已收件',n));msg('補充葡萄');msg('補充西瓜');wait(txt('要怎麼處理',n));t=time.time()
    while time.time()-t<30 and sum(rep(n)(e) for e in log)<2: time.sleep(.2)
    a=[e for e in log[n:] if '📋' in str(e[1].get('text',''))];ck('沒選就合成下一題',len(a)==2 and '補充葡萄\n補充西瓜' in P()[-1][1] and '第 2 題' in a[1][1]['text'])
  else:
    n=len(log);msg('慢題三');wait(txt('已收件',n));cb('w:stop');ck('停止',wait(txt('已停止這一題',n)));k=len(P());time.sleep(4);ck('停止後不再呼叫',len(P())==k and not any(rep(n)(e) for e in log))
    msg('/status');ck('停止後正常',wait(txt('執行中',n)));n=len(log);msg('/stop');ck('沒開會時',wait(txt('沒有在開會',n)))
    new();n=len(log);msg('慢題四');wait(txt('互評中',n));msg('/stop');r=wait(rep(n));ck('互評中停止保留回答',r and '已停止互評' in str(log[n:]) and '🟢 ChatGPT' in r[1]['text']);i=[b['callback_data'] for x in r[1]['reply_markup']['inline_keyboard'] for b in x][0].split(':')[1]
    n=len(log);cb('m:%s'%i);wait(txt('輪互評中',n));cb('w:stop');ck('再議可停',wait(txt('原本的結果沒有變',n)))
    new();n=len(log);msg('長問題'+'甲'*1800+'尾巴條件');wait(rep(n));n=len(log);msg('接著');wait(rep(n));ck('長問題完整帶入','甲尾巴條件' in P()[-1][1])
    n=len(log);cb('w:join');ck('過期按鈕',wait(txt('已經結束了',n)))
  ck('收訊連線不重疊',multi[0]==1)
elif sc in('topic','topic2'):
  def P():
    try: return [json.loads(l) for l in open('data_%s/prompts.txt'%sys.argv[3])]
    except FileNotFoundError: return []
  def ask(q):
    n=len(log);k=len(P());msg(q);r=wait(lambda e:e in log[n:] and '📋' in str(e[1].get('text','')),20);return r and r[1],[p for p in P()[k:] if '問題：'+q in p[1]]
  if sc=='topic':
    msg('/new YT創遊戲');ck('命名話題',wait(txt('已開新話題「YT創遊戲」')))
    r,p=ask('第一題蘋果');ck('第一題無背景',len(p)==7 and not any('先前討論' in x[1] for x in p));ck('顯示話題','🧵 第 1 題' in r['text'])
    r,p=ask('第二題香蕉');ck('七次呼叫都帶前文',len(p)==7 and all('第一題蘋果' in x[1] for x in p));i=[b['callback_data'] for x in r['reply_markup']['inline_keyboard'] for b in x][0].split(':')[1]
    n=len(log);cb('t:new');wait(txt('開新話題，前面',n));r,p=ask('別的事情橘子');ck('新話題不混',r and '🧵 第 1 題' in r['text'] and not any('香蕉' in x[1] for x in p))
    n=len(log);cb('n:%s'%i);wait(txt('記得這個話題',n));r,p=ask('第三題葡萄');ck('舊按鈕回到原話題','🧵 第 3 題' in r['text'] and '香蕉' in p[0][1] and '橘子' not in p[0][1])
    for q in ['第四題','第五題','第六題']: ask(q)
    n=len(log);r,p=ask('第七題');ck('自動整理重點',wait(txt('重點整理好了',n)))
    r,p=ask('第八題');ck('帶重點和最近原文','先前討論的重點' in p[0][1] and '第七題' in p[0][1] and '第一題蘋果' in p[0][1] and '第 1 題的結果' not in p[0][1] and '第 7 題的結果' in p[0][1])
    n=len(log);msg('/sum');r=wait(txt('的重點\n',n));ck('看重點','測試重點' in r[1]['text']);by=re.search('── (.+) 整理，(.+) 檢查',r[1]['text']);ck('兩家不同',by and by[1]!=by[2]);k=[b['callback_data'] for x in r[1]['reply_markup']['inline_keyboard'] for b in x];q0=[p for p in P() if '待檢查的摘要' in p[1]];ck('檢查時附原文',q0 and '第一題蘋果' in q0[0][1])
    n=len(log);cb([x for x in k if ':rd:' in x][0]);r=wait(txt('的重點\n',n));b2=re.search('── (.+) 整理',r[1]['text']);ck('換一家重做',b2 and b2[1]!=by[1] and '第一題蘋果' in [p for p in P() if '讓 AI 下次能接著聊' in p[1]][-1][1])
    n=len(log);cb([x for x in k if ':fx:' in x][0]);wait(txt('要補充或更正',n));msg('預算五萬');ck('更正重點',wait(txt('測試重點：預算五萬',n)))
    n=len(log);cb('m:%s'%i);r=wait(txt('討論 2 輪',n));ck('再議不增加題數',r and '第 8 題' in r[1]['text'])
    n=len(log);cb('t:go:../../x');ck('擋下異常編號',wait(txt('找不到這個話題',n)))
    n=len(log);cb('t:new',u=7);msg('/new 壞',u=7);time.sleep(1.5);ck('陌生人不能操作',len(log)==n)
  else:
    ck('上線顯示話題',wait(txt('目前話題：YT創遊戲')))
    r,p=ask('隔天接著聊');ck('重開後接得上','第 9 題' in r['text'] and '預算五萬' in p[0][1])
    n=len(log);msg('/topics');r=wait(txt('話題清單',n));b=[x[0] for x in r[1]['reply_markup']['inline_keyboard']];print([x['text'] for x in b]);ck('清單',len(b)==3 and b[0]['text'].startswith('👉 YT創遊戲・9 題'))
    cb(b[1]['callback_data']);wait(txt('已切換到「別的事情橘子',n));r,p=ask('橘子續');ck('切換話題','🧵 第 2 題' in r['text'] and '預算' not in p[0][1])
    n=len(log);cb('t:ls:0',mt='🧵 話題清單');ck('清單原地更新',wait(lambda e:e in log[n:] and e[0]=='editMessageText'))
elif sc=='copy':
  def u(e,x): t=e['text'].encode('utf-16-le');return t[x['offset']*2:(x['offset']+x['length'])*2].decode('utf-16-le')
  n=len(log);msg('/new 文案');wait(txt('已開新話題',n));n=len(log);msg('文案題 幫我寫');r=wait(txt('整理，討論',n))[1];print(r['text'][:260]);p=[u(r,x) for x in r['entities'] if x['type']=='pre'];L=[u(r,x) for x in r['entities'] if x['type']=='text_link']
  ck('三個框各自獨立',len(p)==3 and p[0]=='😀您好，**想請問** 12/31 有停車位嗎？\n第二行' and p[1]=='有停車位嗎？' and p[2]=='很長的內文'*80);ck('框外照舊',L==['參考','官網'] and '```' not in r['text'] and '**兩種' not in r['text'] and '📋 ①' in r['text'])
  k=r['reply_markup']['inline_keyboard'];ck('短的有按鈕',[b['text'] for b in k[0]]==['📋 複製①','📋 複製②'] and k[0][0]['copy_text']['text']==p[0] and 'callback_data' not in k[0][0]);ck('原本按鈕還在',k[1][0]['callback_data'].startswith('v:') and k[-1][0]['callback_data']=='t:new')
  i=k[1][0]['callback_data'].split(':')[1];cb('x:'+i);d=wait(lambda e:e[0]=='sendDocument')[1];ck('匯出沒有符號','```' not in d and '有停車位嗎' in d)
  n=len(log);msg('/each 文案題 各自');r=wait(txt('第 2 題',n));a=[e[1] for e in log[n:] if e[0]=='sendMessage' and 'entities' in e[1]];q=[u(e,x) for e in a for x in e['entities'] if x['type']=='pre'];ck('三家共九個框',len(q)==9 and all(x in p for x in q) and '📋 ⑨' in str([e['text'] for e in a]))
  n=len(log);msg('/new');wait(txt('開新話題',n));n=len(log);msg('一般問題');r=wait(txt('整理，討論',n))[1];ck('一般問題沒有框','pre' not in str(r.get('entities')) and 'copy_text' not in str(r))
  n=len(log);reject[0]=1;msg('文案題 拒收');r=wait(txt('第 2 題',n));time.sleep(1);r=[e[1] for e in log[n:] if '第 2 題' in str(e[1].get('text',''))][-1];ck('格式被拒仍送達','entities' not in r and 'copy_text' not in str(r) and r['reply_markup']['inline_keyboard'][0][0]['callback_data'].startswith('v:'))
elif sc=='name':
  Q='今年要結束了 我老婆想去101看煙火跨年 但通常塞爆怎麼辦'
  def ask(q):
    n=len(log);msg(q);r=wait(lambda e:e in log[n:] and '📋' in str(e[1].get('text','')),20);return r and r[1]
  def P(): return [json.loads(l)[1] for l in open('data_%s/prompts.txt'%sys.argv[3])]
  def nm():
    n=len(log);msg('/topics');return wait(txt('話題清單',n))[1]['reply_markup']['inline_keyboard'][0][0]['text'].replace('👉 ','').split('・')[0]
  r=ask('/each '+Q);t=r['text'];ck('沒結論時尾巴不重複問題',t.endswith('🧵 第 1 題\n直接打字就會接著聊'))
  r=ask('那幾點要到');t=r['text'];print(t);ck('自動取名',t.endswith('\n🧵 第 2 題') and nm()=='跨年看101');ck('結論不露出名稱行','話題名稱' not in t);ck('取名看第一題','這個話題的第一題是：今年要結束了' in P()[-1])
  ck('思考有冒號','思考：自動' in t)
  k=len(P());r=ask('第三題');ck('有名字就不再取',not any('話題名稱' in p for p in P()[k:]) and nm()=='跨年看101')
  def rn(): 
    n=len(log);msg('/topics');b=wait(txt('話題清單',n))[1]['reply_markup']['inline_keyboard'][0][0];n=len(log);cb(b['callback_data']);x=wait(txt('已切換到',n))[1]['reply_markup']['inline_keyboard'][0];n=len(log);cb(x[0]['callback_data']);ck('問新名字',x[0]['text']=='✏️ 改名' and wait(txt('要改成什麼名字',n)))
  k=len(P());rn();n=len(log);msg('太長'*11);ck('太長請重打',wait(txt('名字太長了',n)));n=len(log);msg('101跨年計畫');ck('改名',wait(txt('已改名為「101跨年計畫」',n)))
  rn();n=len(log);msg('/cancel');ck('可取消改名',wait(txt('已取消',n)));ck('改名不用額度',len(P())==k)
  r=ask('第四題');ck('改名後內容還在',r['text'].endswith('\n🧵 第 4 題') and nm()=='101跨年計畫' and '101看煙火' in P()[-1])
  n=len(log);msg('/new');wait(txt('開新話題',n));r=ask(Q);ck('第一題就取名',nm()=='跨年看101' and '🧵 第 1 題\n直接打字' in r['text'])
  import glob;d=os.path.dirname(glob.glob('data_name/**/話題/*.json',recursive=True)[0]) if glob.glob('data_name/**/話題/*.json',recursive=True) else ''
  old=dict(Id='20260101-000000',Name='今年要結束了 我老婆有想去101看煙火跨年 但通常101塞爆…',Updated='2026-01-01 00:00:00',Sum='',Done=0,By='',Check='',Prev='',PrevDone=0,Note='',Turns=[dict(Id='20260101-000001',Q='今年要結束了\n我老婆有想去101看煙火跨年\n但通常101塞爆 怎麼辦',A='去淡水')])
  json.dump(old,open(d+'/20260101-000000.json','w'),ensure_ascii=False)
  n=len(log);cb('t:go:20260101-000000');wait(txt('已切換到',n));r=ask('舊話題續問');ck('舊話題也換短名稱',r['text'].endswith('\n🧵 第 2 題') and nm()=='跨年看101')
  n=len(log);msg('/new 台中三天兩夜親子旅行');wait(txt('已開新話題',n));ask('台中三天兩夜親子旅行怎麼排');ck('自己取的不會被換',nm()=='台中三天兩夜親子旅行');ck('字數放寬','3000 字' in P()[-1])
elif sc=='each':
  n=len(log);msg('/each 長文 貓狗哪個好養？30字');r=wait(txt('Gemini：出席',n));ck('各自回答不總結',r and '整理，討論' not in str(log[n:]));kb=[b for x in r[1]['reply_markup']['inline_keyboard'] for b in x];b=[b for b in kb if '請他們互評' in b['text']];ck('有互評按鈕',b)
  ck('三家都在',all(x in str(log[n:]) for x in ['🟢 ChatGPT','🟠 Claude','🔵 Gemini']))
  n=len(log);cb(b[0]['callback_data']);ck('事後互評總結',wait(txt('討論 1 輪',n)))
  n=len(log);msg('/each');ck('先指令再問',wait(txt('請輸入問題',n)));msg('1+1？');r=wait(txt('Gemini：出席',n));ck('單次各自',r and '整理，討論' not in r[1]['text'])
  n=len(log);msg('2+2？');ck('下一題恢復圓桌',wait(txt('整理，討論',n)))
elif sc=='usage':
  E=lambda n:lambda e:e in log[n:] and e[0]=='editMessageText' and '剩餘用量' in e[1]['text']
  n=len(log);msg('/usage');r=wait(E(n));t=r[1]['text'];print(t);ck('ChatGPT','當下 剩 58%' in t and '['+'🟩'*6+'⬜'*4+']▪' in t and '本週 剩 93%' in t);ck('Gemini','當下 剩 15%' in t and '[🟥🟥⬜' in t and '本週 剩 96%' in t and '44%' not in t);ck('Claude 自動取得','當下 剩 72%' in t.split('🟠')[1]);ck('沒有 token','token' not in t)
  n=len(log);msg('/settings');r=wait(txt('圓桌設定',n));ck('設定頁有用量按鈕',r[1]['reply_markup']['inline_keyboard'][-1][0]['callback_data']=='q:new');n=len(log);cb('q:new',m=3);wait(E(n));time.sleep(.5);ck('不動設定頁',not any(e[1].get('message_id')==3 for e in log[n:]))
  n=len(log);cb('q:all',m=77);r=wait(E(n));time.sleep(.5);print(r[1]['text']);ck('只有一顆按鈕',[b['text'] for x in r[1]['reply_markup']['inline_keyboard'] for b in x]==['🔄 重新查詢']);ck('Claude 失敗時註明舊數字','Claude 這次沒查到' in r[1]['text'] and '剩 62%' in r[1]['text']);ck('換掉舊的',any(e[0]=='deleteMessage' and e[1]['message_id']==77 for e in log[n:]))
  n=len(log);cb('q:claude',m=78);r=wait(E(n));ck('舊按鈕也能用，三家更新',r and '剩 42%' in r[1]['text'].split('🟠')[1] and '沒查到' not in r[1]['text'])
elif sc=='usagepic':
  n=len(log);msg('/usage');r=wait(lambda e:e[0]=='sendPhoto');ck('傳圖片',r and 'PNG' in r[1] and '剩餘用量' in r[1] and 'q:all' in r[1] and 'q:claude' not in r[1]);time.sleep(.5);ck('拿掉查詢中',any(e[0]=='deleteMessage' for e in log[n:]))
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
