import tkinter as tk
from tkinter import simpledialog,messagebox
import os,json,hashlib,secrets,hmac,threading,queue,datetime,re,webbrowser,urllib.request,urllib.parse,sqlite3
from pathlib import Path
from app_config import load_branding

BRANDING=load_branding()
APP_NAME=BRANDING['app_name']
ROOT_DIR=Path(__file__).resolve().parent
D=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/BRANDING['data_folder']
D.mkdir(parents=True,exist_ok=True)
BG=BRANDING['background_color']; BLUE=BRANDING['accent_color']; FG='#d9e8ff'
root=tk.Tk(); root.title(APP_NAME); root.geometry('820x540'); root.configure(bg=BG)
q=queue.Queue(); speech=queue.Queue(); unlocked=False; mini=None; history=[]; last=datetime.datetime.now(); asked=False; busy=False
cfg=D/'auth.json'; prefs=D/'private_profile.json'

def user_address():
    try:
        return str(json.loads(prefs.read_text(encoding='utf-8')).get('address_as') or 'Sir')
    except (OSError,ValueError,TypeError):
        return 'Sir'

def digest(p,s):
    return hashlib.scrypt(p.encode(),salt=bytes.fromhex(s),n=16384,r=8,p=1).hex()

def savepass(p):
    s=secrets.token_hex(16)
    cfg.write_text(json.dumps({'salt':s,'hash':digest(p,s)}))

def speak_worker():
    while True:
        t=speech.get()
        try:
            import pyttsx3
            e=pyttsx3.init(); e.say(t); e.runAndWait(); e.stop()
        except Exception:
            pass

threading.Thread(target=speak_worker,daemon=True).start()

def say(t):
    status.set(t); speech.put(t)

def auth():
    global unlocked
    if not cfg.exists():
        p=simpledialog.askstring(APP_NAME+' • Setup','Create your password (8+ characters)',show='*',parent=root)
        if not p or len(p)<8:
            root.destroy(); return
        p2=simpledialog.askstring(APP_NAME,'Repeat password',show='*',parent=root)
        if p!=p2:
            root.destroy(); return
        savepass(p)
    say('Enter your password, '+user_address()+'.')
    for _ in range(3):
        p=simpledialog.askstring(APP_NAME+' • Locked','Enter your password, '+user_address(),show='*',parent=root)
        if p is None: break
        a=json.loads(cfg.read_text())
        if hmac.compare_digest(digest(p,a['salt']),a['hash']):
            unlocked=True
            if not prefs.exists():
                nickname=simpledialog.askstring(APP_NAME+' • Personalization','How should I address you? (e.g., Master Sanjid)',parent=root)
                if nickname and len(nickname.strip())<=80:
                    prefs.write_text(json.dumps({'address_as':nickname.strip()},ensure_ascii=False),encoding='utf-8')
            say('Welcome, '+user_address()+'.')
            return
        messagebox.showerror(APP_NAME,'Incorrect password')
    root.destroy()

def change():
    if not unlocked:return
    a=json.loads(cfg.read_text())
    p=simpledialog.askstring(APP_NAME,'Current password',show='*')
    if not p or not hmac.compare_digest(digest(p,a['salt']),a['hash']):return
    n=simpledialog.askstring(APP_NAME,'New password (8+ characters)',show='*')
    if n and len(n)>=8 and n==simpledialog.askstring(APP_NAME,'Repeat new password',show='*'):
        savepass(n)

status=tk.StringVar(value='Locked'); entry=tk.StringVar()

def bat(c,x,y,w):
    pts=[(-1,-.32),(-.67,-.22),(-.42,-.38),(-.23,-.12),(-.13,-.12),(-.11,-.4),(0,-.25),(.11,-.4),(.13,-.12),(.23,-.12),(.42,-.38),(.67,-.22),(1,-.32),(.83,.02),(.67,.09),(.48,.04),(.33,.25),(.17,.18),(0,.49),(-.17,.18),(-.33,.25),(-.48,.04),(-.67,.09),(-.83,.02)]
    c.delete('bat')
    logo=ROOT_DIR/'assets'/'logo.png'
    if logo.exists():
        try:
            from PIL import Image,ImageTk
            art=Image.open(logo).convert('RGBA')
            art.thumbnail((max(1,int(w*1.95)),max(1,int(w*1.1))),Image.Resampling.LANCZOS)
            c._bat_image=ImageTk.PhotoImage(art,master=c)
            c.create_image(x,y,image=c._bat_image,tags='bat')
            return
        except Exception:pass
    c.create_polygon(*[v for a,b in pts for v in (x+a*w,y+b*w)],fill=BLUE,outline='#79b5ff',width=1,tags='bat')

def floatmode():
    global mini
    if not unlocked or mini:return
    root.withdraw()
    mini=tk.Toplevel(root);mini.overrideredirect(True);mini.attributes('-topmost',True)
    mini.configure(bg=BG);mini.geometry('108x72+900+100')
    try:mini.wm_attributes('-transparentcolor',BG)
    except tk.TclError:pass
    c=tk.Canvas(mini,width=108,height=72,bg=BG,highlightthickness=0);c.pack()
    bat(c,54,36,50)
    def down(e):mini.dx=e.x;mini.dy=e.y
    def drag(e):mini.geometry(f'+{e.x_root-mini.dx}+{e.y_root-mini.dy}')
    def restore(e=None):
        global mini
        mini.destroy();mini=None;root.deiconify()
    c.bind('<Button-1>',down);c.bind('<B1-Motion>',drag)
    c.bind('<Double-Button-1>',restore);c.bind('<Button-3>',restore)

def db():
    return sqlite3.connect(D/'data.db')

with db() as con:
    con.execute('create table if not exists reminders(id integer primary key, due text, text text, done integer default 0)')
    con.execute('create table if not exists history(ts text, role text, text text)')

def log(role,t):
    with db() as con:
        con.execute('insert into history values(?,?,?)',(datetime.datetime.now().isoformat(),role,t))

def showhistory():
    if not unlocked:return
    w=tk.Toplevel(root);w.title('History')
    t=tk.Text(w,bg=BG,fg=FG);t.pack(fill='both',expand=True)
    with db() as con:
        for ts,r,s in con.execute('select * from history order by ts'):
            t.insert('end',f'{ts[:16]} {r}: {s}\n\n')
    t.configure(state='disabled')

def ai(t):
    try:
        data=json.dumps({'model':'qwen3:4b','messages':[{'role':'system','content':f'You are {APP_NAME}, a personal assistant. Address the user as {user_address()}. Reply in the user language. You cannot execute actions; never pretend you did.'}]+history[-12:],'stream':False,'think':False}).encode()
        req=urllib.request.Request('http://127.0.0.1:11434/api/chat',data=data,headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=180) as r:ans=json.load(r)['message']['content']
        q.put(('answer',ans))
    except Exception:
        q.put(('answer','Local AI unavailable. Start Ollama and install qwen3:4b.'))

def submit(t=None):
    global last,asked,busy
    if not unlocked:return
    t=(t or entry.get()).strip();entry.set('')
    if not t:return
    last=datetime.datetime.now();asked=False;log('You',t)
    m=re.match(r'(?:remind me in|timer)\s+(\d+)\s*(seconds?|minutes?|hours?)\s*(.*)',t,re.I)
    if m:
        sec=int(m[1])*({'s':1,'m':60,'h':3600}[m[2][0].lower()])
        due=last+datetime.timedelta(seconds=sec)
        with db() as con:
            con.execute('insert into reminders(due,text) values(?,?)',(due.isoformat(),m[3] or 'Timer finished'))
        say('Reminder set for '+due.strftime('%H:%M:%S'));return
    if t.lower().startswith('search '):
        webbrowser.open('https://www.google.com/search?q='+urllib.parse.quote(t[7:]))
        say('Opening search.');floatmode();return
    apps={'notepad':'notepad.exe','calculator':'calc.exe','word':'winword.exe','excel':'excel.exe'}
    if t.lower().startswith('open ') and t[5:].lower() in apps:
        try:
            os.startfile(apps[t[5:].lower()]);say('Opening application.');floatmode()
        except Exception:say('Application not found.')
        return
    if t.lower().startswith('type '):
        if messagebox.askokcancel(APP_NAME,'Switch to target window within 5 seconds. Text will be pasted, not submitted.'):
            root.clipboard_clear();root.clipboard_append(t[5:]);floatmode()
            def paste():
                try:
                    import pyautogui
                    pyautogui.hotkey('ctrl','v')
                except Exception:q.put(('notice','Typing unavailable.'))
            root.after(5000,paste)
        return
    if busy:say('Please wait for the current answer.');return
    history.append({'role':'user','content':t});busy=True
    status.set('Thinking…')
    threading.Thread(target=ai,args=(t,),daemon=True).start()

def listen():
    if not unlocked:return
    status.set('Listening…')
    def work():
        try:
            import sounddevice as sd,numpy as np
            from faster_whisper import WhisperModel
            global model
            audio=sd.rec(16000*7,samplerate=16000,channels=1,dtype='float32');sd.wait()
            if 'model' not in globals():
                model=WhisperModel('base',device='cpu',compute_type='int8')
            seg,_=model.transcribe(np.squeeze(audio))
            q.put(('input',' '.join(s.text for s in seg)))
        except Exception as e:
            q.put(('notice','Microphone error: '+str(e)))
    threading.Thread(target=work,daemon=True).start()

def tick():
    global busy,asked
    while not q.empty():
        k,t=q.get()
        if k=='input':submit(t)
        elif k=='answer':
            busy=False;history.append({'role':'assistant','content':t})
            log(APP_NAME,t);say(t)
        else:say(t)
    if unlocked:
        now=datetime.datetime.now()
        with db() as con:
            for i,t in con.execute('select id,text from reminders where done=0 and due<=?',(now.isoformat(),)).fetchall():
                con.execute('update reminders set done=1 where id=?',(i,))
                say('Reminder, '+user_address()+': '+t)
                messagebox.showinfo(APP_NAME+' Reminder',t)
        if not asked and (now-last).total_seconds()>600:
            asked=True;say(user_address()+', would you like to continue or close '+APP_NAME+'?')
    root.after(300,tick)

def btn(parent,text,cmd):
    return tk.Button(parent,text=text,command=cmd,bg='#14233b',fg=FG,activebackground=BLUE,activeforeground='white',relief='flat',padx=12,pady=8)

bar=tk.Frame(root,bg=BG);bar.pack(fill='x',padx=16,pady=12)
tk.Label(bar,text=' '.join(APP_NAME.upper()),bg=BG,fg=BLUE,font=('Segoe UI',22,'bold')).pack(side='left')
for t,f in [('Mini',floatmode),('History',showhistory),('Password',change)]:
    btn(bar,t,f).pack(side='right',padx=3)
c=tk.Canvas(root,bg=BG,highlightthickness=0,height=260);c.pack(fill='both',expand=True)
c.bind('<Configure>',lambda e:bat(c,e.width/2,e.height/2,min(e.width/3,220)))
tk.Label(root,textvariable=status,bg=BG,fg=FG,wraplength=750,font=('Segoe UI',12)).pack(pady=10)
bottom=tk.Frame(root,bg=BG);bottom.pack(fill='x',padx=24,pady=20)
e=tk.Entry(bottom,textvariable=entry,bg='#14233b',fg=FG,insertbackground=FG,relief='flat',font=('Segoe UI',13))
e.pack(side='left',fill='x',expand=True,ipady=9)
e.bind('<Return>',lambda _:submit())
btn(bottom,'Send',submit).pack(side='left',padx=5)
btn(bottom,'Mic',listen).pack(side='left')
root.after(150,auth);root.after(300,tick);root.mainloop()
