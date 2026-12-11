#!/usr/bin/env python3
"""Optional desktop mode selector; ClassiCube remains the actual game executable."""
import os, sys, subprocess, pathlib, shutil, socket, threading, queue, time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
ROOT=pathlib.Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
NODE=ROOT / "runtime" / ("node.exe" if os.name=="nt" else "node")
def child_env():
    env=os.environ.copy()
    if getattr(sys,"frozen",False) and sys.platform.startswith("linux"):
        old=env.pop("LD_LIBRARY_PATH_ORIG",None)
        if old is None: env.pop("LD_LIBRARY_PATH",None)
        else: env["LD_LIBRARY_PATH"]=old
    return env
def child_flags():
    return subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0
PORT=25566
class Launcher:
    def __init__(self, root):
        self.root=root; self.bridge=None; self.starting=False; self.messages=queue.Queue(); self.game=None
        root.title('CubeFusion — ClassiCube + Minecraft');root.geometry('680x465');root.minsize(580,400)
        panel=ttk.Frame(root,padding=18);panel.pack(fill='both',expand=True)
        ttk.Label(panel,text='CubeFusion',font=('TkDefaultFont',24,'bold')).pack(anchor='w')
        ttk.Label(panel,text='Choose Classic or Minecraft Java 1.8.9').pack(anchor='w',pady=(0,15))
        row=ttk.Frame(panel);row.pack(fill='x');self.exe=tk.StringVar(value=self.find_exe());ttk.Entry(row,textvariable=self.exe).pack(side='left',fill='x',expand=True);ttk.Button(row,text='Browse ClassiCube',command=self.browse).pack(side='left',padx=6)
        row=ttk.Frame(panel);row.pack(fill='x',pady=14);ttk.Button(row,text='ClassiCube',command=self.classic).pack(side='left',fill='x',expand=True,padx=(0,5));ttk.Button(row,text='Minecraft 1.8',command=self.minecraft).pack(side='left',fill='x',expand=True,padx=(5,0))
        ttk.Label(panel,text='Minecraft mode: open chat and type /mc join server.example:25565').pack(anchor='w');ttk.Label(panel,text='Private sign-in log (never share device codes or tokens)').pack(anchor='w',pady=(12,4))
        self.log=tk.Text(panel,height=10,wrap='word',state='disabled');self.log.pack(fill='both',expand=True);root.after(100,self.poll);root.protocol('WM_DELETE_WINDOW',self.close)
    def find_exe(self):
        for name in ('ClassiCube.exe','ClassiCube','classicube'):
            p=ROOT/name
            if p.is_file():return str(p)
            p=shutil.which(name)
            if p:return p
        return ''
    def browse(self):
        p=filedialog.askopenfilename(title='Select the original ClassiCube executable');
        if p:self.exe.set(p)
    def client(self,args):
        p=pathlib.Path(self.exe.get()).expanduser().resolve()
        if not p.is_file():messagebox.showerror('ClassiCube missing','Select your installed ClassiCube executable.');return
        try:self.game=subprocess.Popen([str(p),*args],cwd=str(p.parent),env=child_env())
        except OSError as e:messagebox.showerror('Launch failed',str(e))
    def classic(self):
        if self.game and self.game.poll() is None:messagebox.showinfo('Game running','Close the current game first.');return
        self.client([])
    def minecraft(self):
        if self.starting:return
        if not pathlib.Path(self.exe.get()).is_file():messagebox.showerror('ClassiCube missing','Select your ClassiCube executable first.');return
        if not (ROOT/'node_modules'/'minecraft-protocol').is_dir():messagebox.showerror('Setup needed','Run npm install in the CubeFusion folder first.');return
        if self.game and self.game.poll() is None:messagebox.showinfo('Game running','Close the current game first.');return
        if self.bridge and self.bridge.poll() is None:self.client(['mc://127.0.0.1:25566/Player/0']);return
        node=str(NODE) if NODE.is_file() else shutil.which('node')
        if not node:messagebox.showerror('Node missing','Install Node.js 22 or newer.');return
        try:
            with socket.socket() as s:s.bind(('127.0.0.1',PORT))
        except OSError:messagebox.showerror('Port in use','Local port 25566 is already in use. Close the other bridge first.');return
        self.bridge_ready=False
        try:
            self.bridge=subprocess.Popen([node,str(ROOT/'src/main.js')],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',env={**child_env(),'CUBEFUSION_PORT':str(PORT)},creationflags=child_flags())
        except OSError as e:
            messagebox.showerror('Bridge launch failed',str(e));return
        def read():
            for line in self.bridge.stdout:self.messages.put(line)
        self.starting=True
        threading.Thread(target=read,daemon=True).start();self.wait_ready(time.monotonic()+8)
    def wait_ready(self,deadline):
        if getattr(self,'bridge_ready',False):self.starting=False;self.bridge_ready=False;self.client(['mc://127.0.0.1:25566/Player/0']);return
        if self.bridge.poll() is not None or time.monotonic()>deadline:self.starting=False;messagebox.showerror('Bridge failed','See private log; you can use manual Direct connect if needed.');return
        self.root.after(100,lambda:self.wait_ready(deadline))
    def poll(self):
        try:
            while True:
                s=self.messages.get_nowait();self.log.configure(state='normal');self.log.insert('end',s);self.log.see('end');self.log.configure(state='disabled');
                if 'CubeFusion ready at' in s:self.bridge_ready=True
        except queue.Empty:pass
        self.root.after(100,self.poll)
    def close(self):
        if self.bridge and self.bridge.poll() is None:self.bridge.terminate()
        self.root.destroy()
if __name__=='__main__':
    if '--self-test' in sys.argv:
        sys.exit(0 if NODE.is_file() and (ROOT/'src/main.js').is_file() else 1)
    Launcher(tk.Tk());tk.mainloop()
