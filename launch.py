#!/usr/bin/env python3
"""CubeFusion desktop launcher and Java inventory companion."""
import os,sys,subprocess,pathlib,shutil,socket,threading,queue,time,tempfile,json,uuid
import tkinter as tk
import zipfile
from tkinter import ttk,filedialog,messagebox
from packtools import convert
ROOT=pathlib.Path(sys.executable if getattr(sys,'frozen',False) else __file__).resolve().parent
NODE=ROOT/'runtime'/('node.exe' if os.name=='nt' else 'node');PORT=25566
BG='#101923';PANEL='#192636';FG='#e8f3f4';MUTED='#93a8b9';ACC='#75e2b0';BTN='#284258'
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
        self.root=root;self.bridge=None;self.game=None;self.starting=False;self.messages=queue.Queue();self.control=tempfile.TemporaryDirectory(prefix='cubefusion-');self.dir=pathlib.Path(self.control.name);self.pack=ROOT/'assets/default-pack.zip';self.user_pack=pathlib.Path.home()/'.cubefusion'/'appearance-0.7.zip';self.state={};self.last_state='';self.inventory_window=None;self.inv_buttons=[];self.slot_buttons=[]
        root.title('CubeFusion | PvP Hotfix 0.8.1');root.geometry('840x650');root.minsize(720,580);root.configure(bg=BG)
        try:self.icon=tk.PhotoImage(file=str(ROOT/'assets/icon.png'));root.iconphoto(True,self.icon)
        except tk.TclError:self.icon=None
        style=ttk.Style();style.theme_use('clam');style.configure('TFrame',background=BG);style.configure('TLabel',background=BG,foreground=FG);style.configure('TButton',background=BTN,foreground=FG,padding=9,borderwidth=0);style.map('TButton',background=[('active','#385a73'),('disabled','#23303a')]);style.configure('Accent.TButton',background=ACC,foreground=BG,font=('TkDefaultFont',11,'bold'));style.map('Accent.TButton',background=[('active','#a0f2c9')]);style.configure('TEntry',fieldbackground=PANEL,foreground=FG,insertcolor=FG,padding=7);style.configure('TNotebook',background=BG,borderwidth=0);style.configure('TNotebook.Tab',background=PANEL,foreground=FG,padding=(15,9));style.map('TNotebook.Tab',background=[('selected',BTN)])
        outer=ttk.Frame(root,padding=20);outer.pack(fill='both',expand=True)
        head=ttk.Frame(outer);head.pack(fill='x');
        if self.icon:ttk.Label(head,image=self.icon.subsample(3,3)).pack(side='left',padx=(0,15));self.logo=self.icon.subsample(3,3)
        # Keep image reference and use correct label image.
        if self.icon:head.winfo_children()[0].configure(image=self.logo)
        titles=ttk.Frame(head);titles.pack(side='left',fill='x',expand=True);ttk.Label(titles,text='CUBEFUSION',font=('TkDefaultFont',25,'bold'),foreground=ACC).pack(anchor='w');ttk.Label(titles,text='PVP HOTFIX  /  0.8.1    •    Two worlds, one engine',foreground=MUTED).pack(anchor='w')
        self.status=tk.StringVar(value='READY  •  Offline');ttk.Label(head,textvariable=self.status,foreground=ACC).pack(side='right')
        tabs=ttk.Notebook(outer);tabs.pack(fill='both',expand=True,pady=(18,0));play=ttk.Frame(tabs,padding=14);assets=ttk.Frame(tabs,padding=14);logs=ttk.Frame(tabs,padding=14);tabs.add(play,text='PLAY');tabs.add(assets,text='APPEARANCE');tabs.add(logs,text='CONNECTION LOG')
        ttk.Label(play,text='Choose your world',font=('TkDefaultFont',16,'bold')).pack(anchor='w',pady=(0,10));row=ttk.Frame(play);row.pack(fill='x');ttk.Button(row,text='CLASSICUBE  |  Original game',command=self.classic).pack(side='left',expand=True,fill='x',padx=(0,5));ttk.Button(row,text='MINECRAFT  |  Java 1.8.9',style='Accent.TButton',command=self.minecraft).pack(side='left',expand=True,fill='x',padx=(5,0))
        ttk.Button(play,text='SINGLEPLAYER  |  Create or open world',command=self.singleplayer).pack(fill='x',pady=(8,0))
        ttk.Label(play,text='Minecraft server address (optional; blank opens lobby)',foreground=MUTED).pack(anchor='w',pady=(18,4));self.target=tk.StringVar();ttk.Entry(play,textvariable=self.target).pack(fill='x')
        ttk.Label(play,text='ClassiCube executable',foreground=MUTED).pack(anchor='w',pady=(12,4));row=ttk.Frame(play);row.pack(fill='x');self.exe=tk.StringVar(value=self.find_exe());ttk.Entry(row,textvariable=self.exe).pack(side='left',fill='x',expand=True);ttk.Button(row,text='Browse',command=self.browse).pack(side='left',padx=(5,0))
        row=ttk.Frame(play);row.pack(fill='x',pady=16);ttk.Button(row,text='Open Java inventory',command=self.open_inventory).pack(side='left',fill='x',expand=True);ttk.Button(row,text='Join address',command=lambda:self.action('join',target=self.target.get().strip())).pack(side='left',padx=5);ttk.Button(row,text='Disconnect game',command=self.stop_game).pack(side='left')
        ttk.Label(play,text='Microsoft sign-in codes appear only in the private connection log.\nUse 1–9 and mouse wheel to select items; /mc use to interact.\nPress E in the game for Java inventory; Tab opens the creative catalogue.',foreground=MUTED,wraplength=660,justify='left').pack(anchor='w')
        ttk.Label(assets,text='Resource packs',font=('TkDefaultFont',16,'bold')).pack(anchor='w');self.pack_status=tk.StringVar(value='Horizon original fallback atlas');ttk.Label(assets,textvariable=self.pack_status,wraplength=620).pack(anchor='w',pady=12);ttk.Button(assets,text='Import Java 1.8 resource pack (.zip or .jar)',command=self.import_pack,style='Accent.TButton').pack(fill='x');ttk.Button(assets,text='Use original Horizon atlas',command=self.reset_pack).pack(fill='x',pady=8);ttk.Label(assets,text='Imports local block, item, hotbar and inventory textures.\nAccept the in-game local texture pack prompt. Restart Minecraft mode\nafter changing packs. Complex Java model JSON is not imported.',foreground=MUTED,justify='left',wraplength=630).pack(anchor='w',pady=10)
        self.log=tk.Text(logs,height=10,wrap='word',state='disabled',bg=PANEL,fg=FG,insertbackground=FG,relief='flat');self.log.pack(fill='both',expand=True);ttk.Button(logs,text='Clear log',command=self.clear_log).pack(anchor='e',pady=7);self.tabs=tabs;self.logs=logs
        if self.user_pack.is_file():
            self.pack=self.user_pack;self.pack_status.set('Saved local Java appearance pack')
        elif (ROOT/'client.jar').is_file():
            try:self.load_pack(ROOT/'client.jar')
            except Exception as e:self.pack_status.set('Local JAR import failed: '+str(e))
        root.after(100,self.poll);root.protocol('WM_DELETE_WINDOW',self.close)
    def find_exe(self):
        for n in ('ClassiCube.exe','ClassiCube','classicube'):
            if (ROOT/n).is_file():return str(ROOT/n)
            if shutil.which(n):return shutil.which(n)
        return ''
    def browse(self):
        p=filedialog.askopenfilename(title='Select ClassiCube executable');
        if p:self.exe.set(p)
    def reset_pack(self):
        self.pack=ROOT/'assets/default-pack.zip';self.pack_status.set('Horizon original fallback atlas')
        try:self.user_pack.unlink(missing_ok=True)
        except OSError as e:messagebox.showerror('Appearance',str(e))
    def load_pack(self,p):
        self.user_pack.parent.mkdir(parents=True,exist_ok=True);dest=self.dir/'imported.zip';n,total=convert(ROOT/'assets/catalog.json',dest,p);shutil.copy2(dest,self.user_pack);self.pack=self.user_pack;self.pack_status.set(f'{pathlib.Path(p).name}  •  {n}/{total} textures imported')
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
        self.stop_bridge();node=str(NODE) if NODE.is_file() else shutil.which('node')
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
        try:self.bridge=subprocess.Popen([node,str(ROOT/'src/main.js')],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',env={**child_env(),'CUBEFUSION_PORT':str(PORT),'CUBEFUSION_CONTROL':str(self.dir),'CUBEFUSION_PACK':str(self.pack),'CUBEFUSION_TARGET':'' if local else self.target.get().strip(),'CUBEFUSION_LOCAL':json.dumps(local) if local else '','CUBEFUSION_BANNER_MASKS':str(masks)},creationflags=child_flags())
        except OSError as e:self.starting=False;return messagebox.showerror('Bridge failed',str(e))
        proc=self.bridge
        def read():
            for line in proc.stdout:self.messages.put((proc,line))
        threading.Thread(target=read,daemon=True).start();self.wait_ready(time.monotonic()+10)
    def wait_ready(self,deadline):
        if self.bridge_ready:self.starting=False;self.client(['mc://127.0.0.1:25566/Player/0']);return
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
        (self.dir/'state.json').unlink(missing_ok=True);self.refresh_inventory()
    def stop_game(self):
        if self.game and self.game.poll() is None:
            self.game.terminate()
            try:self.game.wait(timeout=2)
            except subprocess.TimeoutExpired:self.game.kill();self.game.wait()
        if self.bridge and self.bridge.poll() is None:
            time.sleep(.2)
        self.stop_bridge()
    def close(self):self.stop_game();self.control.cleanup();self.root.destroy()
if __name__=='__main__':
    if '--self-test' in sys.argv:sys.exit(0 if NODE.is_file() and (ROOT/'src/main.js').is_file() and (ROOT/'assets/catalog.json').is_file() and (ROOT/'assets/default-pack.zip').is_file() else 1)
    Launcher(tk.Tk());tk.mainloop()
