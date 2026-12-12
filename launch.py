#!/usr/bin/env python3
"""CubeFusion desktop launcher and Java inventory companion."""
import os,sys,subprocess,pathlib,shutil,socket,threading,queue,time,tempfile,json,uuid
import tkinter as tk
import zipfile, re, webbrowser
from tkinter import ttk,filedialog,messagebox
from packtools import convert
from assetvault import read_manifest
from javamenu import JavaMenu
ROOT=pathlib.Path(sys.executable if getattr(sys,'frozen',False) else __file__).resolve().parent
NODE=ROOT/'runtime'/('node.exe' if os.name=='nt' else 'node');PORT=25566
BG='#0b111b';PANEL='#151f30';FG='#edf4ff';MUTED='#9cabc3';ACC='#67e8c3';BTN='#23344c'
def child_env():
    e=os.environ.copy()
    if getattr(sys,'frozen',False) and sys.platform.startswith('linux'):
        old=e.pop('LD_LIBRARY_PATH_ORIG',None)
        if old is None:e.pop('LD_LIBRARY_PATH',None)
        else:e['LD_LIBRARY_PATH']=old
    return e
def child_flags():return subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0
class Launcher:
    def __init__(self,root):
        self.root=root;self.bridge=None;self.game=None;self.starting=False;self.messages=queue.Queue();self.control=tempfile.TemporaryDirectory(prefix='cubefusion-');self.dir=pathlib.Path(self.control.name);self.pack=ROOT/'assets/default-pack.zip';self.user_pack=pathlib.Path.home()/'.cubefusion'/'appearance-0.13.zip';self.state={};self.last_state='';self.inventory_window=None;self.inv_buttons=[];self.slot_buttons=[]
        self.auth_proc=None;self.auth_name=None;self.auth_messages=queue.Queue();self.pending_launch=False;self.chat_offset=0;self.settings_path=pathlib.Path.home()/'.cubefusion'/'launcher-09.json';self.preferences={}
        try:self.preferences=json.loads(self.settings_path.read_text(encoding='utf-8'))
        except (OSError,ValueError):pass
        root.title('CubeFusion | ARCHIVE 0.13.0');root.geometry('1000x760');root.minsize(820,680);root.configure(bg=BG)
        try:self.icon=tk.PhotoImage(file=str(ROOT/'assets/icon.png'));root.iconphoto(True,self.icon)
        except tk.TclError:self.icon=None
        style=ttk.Style();style.theme_use('clam');style.configure('TFrame',background=BG);style.configure('TLabel',background=BG,foreground=FG);style.configure('TButton',background=BTN,foreground=FG,padding=9,borderwidth=0);style.map('TButton',background=[('active','#385a73'),('disabled','#23303a')]);style.configure('Accent.TButton',background=ACC,foreground=BG,font=('TkDefaultFont',11,'bold'));style.map('Accent.TButton',background=[('active','#a0f2c9')]);style.configure('TEntry',fieldbackground=PANEL,foreground=FG,insertcolor=FG,padding=7);style.configure('TRadiobutton',background=BG,foreground=FG,padding=5);style.map('TRadiobutton',background=[('active',PANEL)],foreground=[('active',ACC)]);style.configure('TCombobox',fieldbackground=PANEL,background=BTN,foreground=FG,padding=7);style.configure('TNotebook.Tab',font=('TkDefaultFont',10,'bold'));style.configure('TNotebook',background=BG,borderwidth=0);style.configure('TNotebook.Tab',background=PANEL,foreground=FG,padding=(15,9));style.map('TNotebook.Tab',background=[('selected',BTN)])
        outer=ttk.Frame(root,padding=20);outer.pack(fill='both',expand=True)
        head=ttk.Frame(outer);head.pack(fill='x');
        if self.icon:ttk.Label(head,image=self.icon.subsample(3,3)).pack(side='left',padx=(0,15));self.logo=self.icon.subsample(3,3)
        # Keep image reference and use correct label image.
        if self.icon:head.winfo_children()[0].configure(image=self.logo)
        titles=ttk.Frame(head);titles.pack(side='left',fill='x',expand=True);ttk.Label(titles,text='CUBEFUSION',font=('TkDefaultFont',25,'bold'),foreground=ACC).pack(anchor='w');ttk.Label(titles,text='A R C H I V E    /    0.13.0    •    JAVA 1.8.9 + CLASSIC',foreground=MUTED).pack(anchor='w')
        self.status=tk.StringVar(value='READY  •  Offline');ttk.Label(head,textvariable=self.status,foreground=ACC).pack(side='right')
        tabs=ttk.Notebook(outer);tabs.pack(fill='both',expand=True,pady=(18,0));play=ttk.Frame(tabs,padding=14);assets=ttk.Frame(tabs,padding=14);logs=ttk.Frame(tabs,padding=14);accounts=ttk.Frame(tabs,padding=22);chat=ttk.Frame(tabs,padding=14);tabs.add(play,text='  PLAY  ');tabs.add(accounts,text='  ACCOUNT  ');tabs.add(assets,text='  APPEARANCE  ');tabs.add(chat,text='  CHAT  ');tabs.add(logs,text='  LOGS  ');self.accounts=accounts
        hero=tk.Canvas(play,height=138,bg=BG,highlightthickness=0);hero.pack(fill='x',pady=(0,14));
        def paint_hero(e=None):
            hero.delete('all');w=max(1,hero.winfo_width());h=138
            for i in range(0,w,4):
                t=i/w;hero.create_rectangle(i,0,i+4,h,fill='#%02x%02x%02x'%(int(20+14*t),int(43+13*t),int(54+42*t)),outline='')
            for k in range(8):
                x=w-235+k*44;y=100+(k%3)*15;hero.create_polygon(x-35,y,x,y-32,x+35,y,x,y+32,fill=['#174e56','#206f71','#315f87'][k%3],outline='#387d8a')
            hero.create_text(24,24,anchor='nw',text='THE ARCHIVE UPDATE',fill=ACC,font=('TkDefaultFont',10,'bold'));hero.create_text(24,47,anchor='nw',text='Your worlds. Your way.',fill=FG,font=('TkDefaultFont',25,'bold'));hero.create_text(25,98,anchor='nw',text='Native engine  /  4,096 block slots  /  Java protocol 47',fill=MUTED,font=('TkDefaultFont',11))
        hero.bind('<Configure>',paint_hero);
        ttk.Label(play,text='Choose your world',font=('TkDefaultFont',16,'bold')).pack(anchor='w',pady=(0,10));row=ttk.Frame(play);row.pack(fill='x');ttk.Button(row,text='CLASSICUBE  |  Original game',command=self.classic).pack(side='left',expand=True,fill='x',padx=(0,5));ttk.Button(row,text='MINECRAFT  |  Java 1.8.9',style='Accent.TButton',command=self.minecraft).pack(side='left',expand=True,fill='x',padx=(5,0))
        ttk.Button(play,text='MINECRAFT MAIN MENU  |  Panorama and game options',command=self.java_menu).pack(fill='x',pady=(8,0))
        ttk.Button(play,text='SINGLEPLAYER  |  Create or open world',command=self.singleplayer).pack(fill='x',pady=(8,0))
        ttk.Label(play,text='Minecraft server address (optional; blank opens lobby)',foreground=MUTED).pack(anchor='w',pady=(18,4));self.target=tk.StringVar(value=self.preferences.get('server',''));self.server_box=ttk.Combobox(play,textvariable=self.target,values=self.preferences.get('servers',[]));self.server_box.pack(fill='x')
        ttk.Label(play,text='ClassiCube executable',foreground=MUTED).pack(anchor='w',pady=(12,4));row=ttk.Frame(play);row.pack(fill='x');self.exe=tk.StringVar(value=self.find_exe());ttk.Entry(row,textvariable=self.exe).pack(side='left',fill='x',expand=True);ttk.Button(row,text='Browse',command=self.browse).pack(side='left',padx=(5,0))
        row=ttk.Frame(play);row.pack(fill='x',pady=16);ttk.Button(row,text='Open Java inventory',command=self.open_inventory).pack(side='left',fill='x',expand=True);ttk.Button(row,text='Join address',command=lambda:self.action('join',target=self.target.get().strip())).pack(side='left',padx=5);ttk.Button(row,text='Disconnect game',command=self.stop_game).pack(side='left')
        ttk.Label(play,text='Sign in from the Account tab, or select an offline-mode server profile.\nUse 1–9 and mouse wheel to select items; /mc use to interact.\nPress E in the game for Java inventory; Tab opens the creative catalogue.',foreground=MUTED,wraplength=660,justify='left').pack(anchor='w')
        self.account_mode=tk.StringVar(value=self.preferences.get('mode','microsoft'));self.offline_name=tk.StringVar(value=self.preferences.get('name','Player'));self.account_status=tk.StringVar(value='Microsoft account • Sign in to play online-mode servers')
        ttk.Label(accounts,text='Your Minecraft account',font=('TkDefaultFont',21,'bold')).pack(anchor='w',pady=(0,10));ttk.Label(accounts,textvariable=self.account_status,foreground=ACC,wraplength=700).pack(anchor='w',pady=(0,16))
        ttk.Radiobutton(accounts,text='Microsoft / Java Edition (authenticated multiplayer)',variable=self.account_mode,value='microsoft').pack(anchor='w',pady=7)
        ttk.Button(accounts,text='Sign in / refresh Microsoft account',command=self.sign_in,style='Accent.TButton').pack(fill='x',pady=6)
        ttk.Radiobutton(accounts,text='Offline username (local or explicitly offline-mode servers only)',variable=self.account_mode,value='offline').pack(anchor='w',pady=(24,6));ttk.Entry(accounts,textvariable=self.offline_name).pack(fill='x',pady=5)
        ttk.Label(accounts,text='Online-mode servers always require a valid Java Edition account. Offline profiles never impersonate a Microsoft account. No passwords are entered in CubeFusion.',foreground=MUTED,wraplength=730).pack(anchor='w',pady=12)
        self.device_code=tk.StringVar(value='');ttk.Label(accounts,textvariable=self.device_code,font=('TkDefaultFont',16,'bold'),foreground=ACC).pack(anchor='w',pady=8);ttk.Button(accounts,text='Open official Microsoft sign-in',command=lambda:webbrowser.open('https://www.microsoft.com/link')).pack(anchor='w')
        ttk.Label(chat,text='Unicode chat companion',font=('TkDefaultFont',17,'bold')).pack(anchor='w',pady=(0,10));self.chat_log=tk.Text(chat,wrap='word',state='disabled',bg=PANEL,fg=FG,relief='flat');self.chat_log.pack(fill='both',expand=True);self.chat_message=tk.StringVar();entry=ttk.Entry(chat,textvariable=self.chat_message);entry.pack(fill='x',pady=6);entry.bind('<Return>',lambda e:self.send_chat());ttk.Button(chat,text='Send chat',command=self.send_chat).pack(anchor='e')
        ttk.Label(assets,text='Resource packs',font=('TkDefaultFont',16,'bold')).pack(anchor='w');self.pack_status=tk.StringVar(value='Archive original fallback atlas');ttk.Label(assets,textvariable=self.pack_status,wraplength=620).pack(anchor='w',pady=12);ttk.Button(assets,text='Import Java 1.8 resource pack (.zip or .jar)',command=self.import_pack,style='Accent.TButton').pack(fill='x');ttk.Button(assets,text='Use original Archive atlas',command=self.reset_pack).pack(fill='x',pady=8);ttk.Label(assets,text='Imports local terrain, items, animated tiles, font and inventory textures.\nAccept the in-game local texture pack prompt. Restart Minecraft mode\nafter changing packs. Supported Java block-state models are baked into native geometry. The local archive retains textures, models, fonts, language files and shaders; not all are used by the engine.',foreground=MUTED,justify='left',wraplength=630).pack(anchor='w',pady=10)
        self.log=tk.Text(logs,height=10,wrap='word',state='disabled',bg=PANEL,fg=FG,insertbackground=FG,relief='flat');self.log.pack(fill='both',expand=True);ttk.Button(logs,text='Clear log',command=self.clear_log).pack(anchor='e',pady=7);self.tabs=tabs;self.logs=logs
        if self.user_pack.is_file():
            self.pack=self.user_pack;self.pack_status.set('Saved local Java appearance pack • '+str(read_manifest(self.pack).get('count',0))+' archived resources')
        elif (ROOT/'client.jar').is_file():
            try:self.load_pack(ROOT/'client.jar')
            except Exception as e:self.pack_status.set('Local JAR import failed: '+str(e))
        root.after(100,self.poll);root.protocol('WM_DELETE_WINDOW',self.close)
    def save_preferences(self):
        server=self.target.get().strip();servers=[server,*self.preferences.get('servers',[])] if server else self.preferences.get('servers',[])
        self.preferences={'server':server,'servers':list(dict.fromkeys(servers))[:20],'mode':self.account_mode.get(),'name':self.offline_name.get()}
        self.server_box.configure(values=self.preferences['servers'])
        try:
            self.settings_path.parent.mkdir(parents=True,exist_ok=True);tmp=self.settings_path.with_suffix('.tmp');tmp.write_text(json.dumps(self.preferences),encoding='utf-8');tmp.replace(self.settings_path)
        except OSError:pass
    def sign_in(self):
        if self.auth_proc and self.auth_proc.poll() is None:return
        node=str(NODE) if NODE.is_file() else shutil.which('node')
        if not node:return messagebox.showerror('Runtime missing','Use the GitHub build.')
        self.tabs.select(self.accounts);self.account_status.set('Connecting to Microsoft…');self.device_code.set('')
        try:self.auth_proc=subprocess.Popen([node,str(ROOT/'src/account.js')],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',env=child_env(),creationflags=child_flags())
        except OSError:return messagebox.showerror('Account','Could not start sign-in')
        proc=self.auth_proc
        def read():
            for line in proc.stdout:
                try:self.auth_messages.put((proc,json.loads(line)))
                except ValueError:pass
            self.auth_messages.put((proc,{'type':'exit','code':proc.wait()}))
        threading.Thread(target=read,daemon=True).start()
    def poll_account(self):
        try:
            while True:
                proc,d=self.auth_messages.get_nowait()
                if proc is not self.auth_proc:continue
                kind=d.get('type')
                if kind=='device':self.device_code.set('Device code: '+str(d.get('code','')));self.account_status.set('Open official sign-in and enter this private code.')
                elif kind=='profile':
                    self.auth_name=d.get('name');self.device_code.set('');self.account_status.set('Signed in as '+str(self.auth_name));self.save_preferences()
                    if self.pending_launch:self.pending_launch=False;self.tabs.select(0);self.minecraft()
                elif kind=='error' or (kind=='exit' and d.get('code')):self.pending_launch=False;self.device_code.set('');self.account_status.set('Sign-in failed. Check Java Edition ownership and multiplayer permission.')
        except queue.Empty:pass
    def send_chat(self):
        self.action('chat',message=self.chat_message.get());self.chat_message.set('')
    def poll_chat(self):
        try:
            p=self.dir/'chat.jsonl';size=p.stat().st_size
            if size<self.chat_offset:self.chat_offset=0
            with p.open('rb') as f:
                f.seek(self.chat_offset);lines=f.read();self.chat_offset=f.tell()
            if lines:
                self.chat_log.configure(state='normal')
                for line in lines.splitlines():
                    try:self.chat_log.insert('end',json.loads(line)+'\n')
                    except (ValueError,TypeError):pass
                if int(self.chat_log.index('end-1c').split('.')[0])>1000:self.chat_log.delete('1.0','500.0')
                self.chat_log.see('end');self.chat_log.configure(state='disabled')
        except OSError:pass
    def find_exe(self):
        for n in ('ClassiCube.exe','ClassiCube','classicube'):
            if (ROOT/n).is_file():return str(ROOT/n)
            if shutil.which(n):return shutil.which(n)
        return ''
    def browse(self):
        p=filedialog.askopenfilename(title='Select ClassiCube executable');
        if p:self.exe.set(p)
    def java_menu(self):
        JavaMenu(self)
    def java_servers(self):
        w=tk.Toplevel(self.root);w.title('Minecraft Multiplayer');w.geometry('620x450');w.transient(self.root)
        body=ttk.Frame(w,padding=18);body.pack(fill='both',expand=True)
        ttk.Label(body,text='Play Multiplayer',font=('TkDefaultFont',20,'bold')).pack(anchor='w')
        ttk.Label(body,text='Saved server addresses',foreground=MUTED).pack(anchor='w',pady=(12,4))
        servers=tk.Listbox(body,bg=PANEL,fg=FG,selectbackground=BTN,relief='flat',height=8);servers.pack(fill='both',expand=True)
        for addr in self.preferences.get('servers',[]):servers.insert('end',addr)
        ttk.Label(body,text='Server address (host[:port])',foreground=MUTED).pack(anchor='w',pady=(12,3));entry=ttk.Entry(body,textvariable=self.target);entry.pack(fill='x')
        def select(e=None):
            if servers.curselection():self.target.set(servers.get(servers.curselection()[0]))
        servers.bind('<<ListboxSelect>>',select)
        def join(e=None):
            if not self.target.get().strip():return messagebox.showinfo('Minecraft','Enter a server address.',parent=w)
            w.destroy();self.minecraft()
        servers.bind('<Double-Button-1>',join);entry.bind('<Return>',join)
        row=ttk.Frame(body);row.pack(fill='x',pady=9);ttk.Button(row,text='Join Server',style='Accent.TButton',command=join).pack(side='left',fill='x',expand=True);ttk.Button(row,text='Account',command=lambda:(w.destroy(),self.tabs.select(1))).pack(side='left',padx=5);ttk.Button(row,text='Cancel',command=w.destroy).pack(side='left');entry.focus_set()
    def reset_pack(self):
        self.pack=ROOT/'assets/default-pack.zip';self.pack_status.set('Archive original fallback atlas')
        try:self.user_pack.unlink(missing_ok=True)
        except OSError as e:messagebox.showerror('Appearance',str(e))
    def load_pack(self,p):
        self.user_pack.parent.mkdir(parents=True,exist_ok=True);dest=self.dir/'imported.zip';n,total=convert(ROOT/'assets/catalog.json',dest,p);shutil.copy2(dest,self.user_pack);self.pack=self.user_pack;self.pack_status.set(f'{pathlib.Path(p).name}  •  {n}/{total} textures imported • {read_manifest(self.pack).get("count",0)} resources archived')
    def import_pack(self):
        p=filedialog.askopenfilename(filetypes=[('Java resource pack or JAR','*.zip *.jar'),('All files','*')]);
        if not p:return
        try:
            self.load_pack(p)
        except Exception as e:messagebox.showerror('Resource pack',str(e))
    def clear_log(self):self.log.configure(state='normal');self.log.delete('1.0','end');self.log.configure(state='disabled')
    def client(self,args):
        p=pathlib.Path(self.exe.get()).expanduser().resolve()
        if not p.is_file():messagebox.showerror('Missing renderer','Select ClassiCube first.');return
        try:self.game=subprocess.Popen([str(p),*args],cwd=str(p.parent),env=child_env())
        except OSError as e:messagebox.showerror('Launch failed',str(e))
    def classic(self):
        if self.game and self.game.poll() is None:return messagebox.showinfo('Running','Close the current game first.')
        self.stop_bridge();self.client([])
    def singleplayer(self):
        from tkinter import simpledialog
        name=simpledialog.askstring('Local worlds','World name (letters, numbers, _ and -):',initialvalue='World',parent=self.root)
        if not name:return
        import re
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,40}',name):return messagebox.showerror('World','Invalid world name')
        existing=(pathlib.Path.home()/'.cubefusion/worlds'/f'{name}.json').is_file()
        mode=1;seed=0;flat=False
        if not existing:
            mode=1 if messagebox.askyesno('Game mode','Create a creative world? No = survival.') else 0
            seed=simpledialog.askinteger('Seed','Numeric seed:',initialvalue=0,parent=self.root)
            if seed is None:return
            flat=messagebox.askyesno('World type','Use a flat world? No = hills.')
        self.minecraft({'name':name,'mode':mode,'seed':seed,'flat':flat})
    def minecraft(self,local=None):
        if self.starting:return
        if self.game and self.game.poll() is None:return messagebox.showinfo('Running','Close the current game first.')
        if not pathlib.Path(self.exe.get()).is_file():return messagebox.showerror('Missing renderer','Select ClassiCube first.')
        if not local and not (ROOT/'node_modules/minecraft-protocol').is_dir():return messagebox.showerror('Setup needed','Use the GitHub Actions package or run npm install.')
        if not local and self.account_mode.get()=='microsoft' and not self.auth_name:
            self.pending_launch=True;self.sign_in();return
        if not local and self.account_mode.get()=='offline' and not re.fullmatch(r'[A-Za-z0-9_]{1,16}',self.offline_name.get()):return messagebox.showerror('Offline profile','Use 1–16 letters, numbers or underscores.')
        self.save_preferences();self.stop_bridge();node=str(NODE) if NODE.is_file() else shutil.which('node')
        if not node:return messagebox.showerror('Node missing','Use the GitHub build package.')
        try:
            with socket.socket() as s:s.bind(('127.0.0.1',PORT))
        except OSError:return messagebox.showerror('Port busy','Close the other CubeFusion bridge.')
        self.bridge_ready=False;self.starting=True
        masks=self.dir/'banner-masks.json'
        masks.unlink(missing_ok=True)
        try:
            with zipfile.ZipFile(self.pack) as z:
                if z.getinfo('fusion-banner-masks.json').file_size<500000:masks.write_bytes(z.read('fusion-banner-masks.json'))
        except (OSError,KeyError,ValueError,zipfile.BadZipFile):pass
        try:self.bridge=subprocess.Popen([node,str(ROOT/'src/main.js')],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',env={**child_env(),'CUBEFUSION_PORT':str(PORT),'CUBEFUSION_CONTROL':str(self.dir),'CUBEFUSION_PACK':str(self.pack),'CUBEFUSION_TARGET':'' if local else self.target.get().strip(),'CUBEFUSION_LOCAL':json.dumps(local) if local else '','CUBEFUSION_BANNER_MASKS':str(masks),'CUBEFUSION_ACCOUNT':json.dumps({'mode':self.account_mode.get(),'name':self.offline_name.get(),'launcherOnly':True})},creationflags=child_flags())
        except OSError as e:self.starting=False;return messagebox.showerror('Bridge failed',str(e))
        proc=self.bridge
        def read():
            for line in proc.stdout:self.messages.put((proc,line))
        threading.Thread(target=read,daemon=True).start();self.wait_ready(time.monotonic()+10)
    def wait_ready(self,deadline):
        if self.bridge_ready:self.starting=False;self.client(['mc://127.0.0.1:25566/'+(self.offline_name.get() if self.account_mode.get()=='offline' and re.fullmatch(r'[A-Za-z0-9_]{1,16}',self.offline_name.get()) else self.auth_name or 'Player')+'/0']);return
        if not self.bridge or self.bridge.poll() is not None or time.monotonic()>deadline:self.starting=False;messagebox.showerror('Bridge failed','See private log.');return
        self.root.after(100,lambda:self.wait_ready(deadline))
    def action(self,type,**kw):
        if not self.bridge or self.bridge.poll() is not None:return
        p=self.dir/('action-'+uuid.uuid4().hex+'.json');tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps({'type':type,**kw}));tmp.replace(p)
    def open_inventory(self):
        if self.inventory_window and self.inventory_window.winfo_exists():self.inventory_window.lift();return
        w=tk.Toplevel(self.root);self.inventory_window=w;w.title('CubeFusion • Java inventory');w.configure(bg=BG);w.geometry('900x670');w.minsize(760,550)
        top=ttk.Frame(w,padding=12);top.pack(fill='both',expand=True);self.inv_title=ttk.Label(top,text='Player inventory',font=('TkDefaultFont',16,'bold'));self.inv_title.pack(anchor='w');self.inv_info=ttk.Label(top,text='Waiting for Minecraft');self.inv_info.pack(anchor='w',pady=5)
        self.slots_frame=ttk.Frame(top);self.slots_frame.pack(fill='both',expand=True);self.inv_buttons=[];self.slot_buttons=[]
        h=ttk.Frame(top);h.pack(fill='x',pady=8)
        for i in range(9):
            b=tk.Button(h,text=str(i+1),bg=BTN,fg=FG,relief='flat',height=2,wraplength=85,command=lambda j=i:self.action('slot',slot=j));b.pack(side='left',expand=True,fill='x',padx=2);self.slot_buttons.append(b)
        self.creative_frame=ttk.Frame(top);self.creative_frame.pack(fill='x');ttk.Label(self.creative_frame,text='Creative: slot / item ID / data / count').pack(side='left');self.creative_fields=[]
        for val in ('36','1','0','64'):
            v=tk.StringVar(value=val);self.creative_fields.append(v);ttk.Entry(self.creative_frame,textvariable=v,width=5).pack(side='left',padx=3)
        ttk.Button(self.creative_frame,text='Set',command=self.creative).pack(side='left');row=ttk.Frame(top);row.pack(fill='x',pady=6);ttk.Button(row,text='Use held item',command=lambda:self.action('use')).pack(side='left');ttk.Button(row,text='Close container',command=lambda:self.action('close')).pack(side='left',padx=6);ttk.Button(row,text='Respawn',command=lambda:self.action('respawn')).pack(side='left');self.refresh_inventory()
    def creative(self):
        try:s,i,d,c=map(lambda x:int(x.get()),self.creative_fields);self.action('creative',slot=s,id=i,damage=d,count=c)
        except ValueError:messagebox.showerror('Invalid item','Enter integer values.')
    def refresh_inventory(self):
        if not self.inventory_window or not self.inventory_window.winfo_exists():return
        inv=self.state.get('inventory',{});items=inv.get('slots',[]);mode=self.state.get('mode');self.inv_title.configure(text=str(inv.get('title','Player inventory'))[:80]);cur=inv.get('cursor');self.inv_info.configure(text=f"{['Survival','Creative','Adventure','Spectator'][mode] if isinstance(mode,int) and 0<=mode<4 else 'Offline'}  |  Cursor: {cur['name'] if cur else 'Empty'}  |  {inv.get('message','')}"+('  |  Waiting for server…' if inv.get('pending') else ''))
        if len(self.inv_buttons)!=len(items):
            for b in self.inv_buttons:b.destroy()
            self.inv_buttons=[]
            for i in range(len(items)):
                b=tk.Button(self.slots_frame,bg=PANEL,fg=FG,relief='flat',height=2,wraplength=85,command=lambda j=i:self.action('click',slot=j,button=0));b.bind('<Button-3>',lambda e,j=i:self.action('click',slot=j,button=1));b.grid(row=i//9,column=i%9,sticky='nsew',padx=2,pady=2);self.slots_frame.columnconfigure(i%9,weight=1);self.inv_buttons.append(b)
        for i,(b,item) in enumerate(zip(self.inv_buttons,items)):b.configure(text=f"{i}  {item['name']}\n×{item['count']}" if item else f'{i}  —',state='disabled' if inv.get('pending') else 'normal')
        for i,b in enumerate(self.slot_buttons):
            hot=self.state.get('hotbar',[]);item=hot[i] if i<len(hot) else None;b.configure(text=f"{i+1}  {item['name'] if item else '—'}",bg=ACC if i==self.state.get('held') else BTN,fg=BG if i==self.state.get('held') else FG)
        if mode==1:self.creative_frame.pack(fill='x',before=self.creative_frame.master.winfo_children()[-1])
        else:self.creative_frame.pack_forget()
    def poll(self):
        self.poll_account();self.poll_chat()
        try:
            while True:
                proc,s=self.messages.get_nowait()
                if proc is not self.bridge:continue
                self.log.configure(state='normal');self.log.insert('end',s);self.log.see('end');self.log.configure(state='disabled');
                if 'CubeFusion ready at' in s:self.bridge_ready=True
                if 'Microsoft sign-in:' in s or ('[Java]' in s and ('error' in s.lower() or 'disconnected' in s.lower() or 'failed' in s.lower() or 'timed out' in s.lower())):self.tabs.select(self.logs)
        except queue.Empty:pass
        try:
            raw=(self.dir/'state.json').read_text()
            if raw!=self.last_state:self.last_state=raw;self.state=json.loads(raw);self.refresh_inventory()
        except (OSError,ValueError):pass
        self.status.set('ONLINE  •  Java 1.8.9' if self.state.get('ready') else 'DISCONNECTED  •  See log' if self.state.get('lastFailure') else self.state.get('connectionStage','').upper() or ('CONNECTING / LOBBY' if self.bridge and self.bridge.poll() is None else 'READY  •  Offline'));self.root.after(100,self.poll)
    def stop_bridge(self):
        if self.bridge and self.bridge.poll() is None:
            self.bridge.terminate()
            try:self.bridge.wait(timeout=2)
            except subprocess.TimeoutExpired:self.bridge.kill();self.bridge.wait()
        self.bridge=None;self.state={};self.last_state=''
        for p in self.dir.glob('action-*.json'):p.unlink(missing_ok=True)
        (self.dir/'state.json').unlink(missing_ok=True);(self.dir/'chat.jsonl').unlink(missing_ok=True);self.chat_offset=0;self.refresh_inventory()
    def stop_game(self):
        if self.game and self.game.poll() is None:
            self.game.terminate()
            try:self.game.wait(timeout=2)
            except subprocess.TimeoutExpired:self.game.kill();self.game.wait()
        if self.bridge and self.bridge.poll() is None:
            time.sleep(.2)
        self.stop_bridge()
    def close(self):
        self.save_preferences();self.stop_game()
        if self.auth_proc and self.auth_proc.poll() is None:self.auth_proc.terminate()
        self.control.cleanup();self.root.destroy()
if __name__=='__main__':
    if '--self-test' in sys.argv:
        # Exercise the frozen importer's actual resource paths, not just file existence.
        try:
            import io
            from PIL import Image
            required=(NODE,ROOT/'src/main.js',ROOT/'assets/catalog.json',ROOT/'assets/cp437.json',ROOT/'assets/default-pack.zip')
            if not all(p.is_file() for p in required):raise RuntimeError('Missing distribution files')
            with tempfile.TemporaryDirectory(prefix='fusion-pack-test-') as tmp:
                source=pathlib.Path(tmp)/'sample.zip'; output=pathlib.Path(tmp)/'converted.zip'
                def png(size):
                    b=io.BytesIO();Image.new('RGBA',size,(255,255,255,255)).save(b,format='PNG');return b.getvalue()
                with zipfile.ZipFile(source,'w') as z:
                    z.writestr('assets/minecraft/textures/blocks/stone.png',png((16,16)))
                    z.writestr('assets/minecraft/textures/font/ascii.png',png((128,128)))
                convert(ROOT/'assets/catalog.json',output,source)
                with zipfile.ZipFile(output) as z:
                    if z.testzip() or 'default.png' not in z.namelist():raise RuntimeError('Font import failed')
                    if read_manifest(output).get('count')!=2:raise RuntimeError('Resource archive import failed')
            sys.exit(0)
        except Exception:
            # Windowed PyInstaller builds may have no standard error stream.
            import traceback
            (ROOT/'self-test-error.txt').write_text(traceback.format_exc(),encoding='utf-8')
            sys.exit(1)
    Launcher(tk.Tk());tk.mainloop()
