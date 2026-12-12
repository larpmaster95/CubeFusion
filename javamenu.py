"""Functional Minecraft-mode launcher menu using only locally imported artwork."""
import io,math,zipfile,tkinter as tk
from tkinter import ttk
from PIL import Image,ImageTk,ImageDraw,ImageFilter
from assetvault import read_manifest
NEAREST=Image.Resampling.NEAREST

def read_art(pack):
    images={}
    names=['gui/title/minecraft','gui/widgets','gui/options_background']+['gui/title/background/panorama_'+str(i) for i in range(6)]
    try:
        with zipfile.ZipFile(pack) as outer:
            info=outer.getinfo('fusion-java-assets.zip')
            if info.file_size>32*1024*1024:return images
            with zipfile.ZipFile(io.BytesIO(outer.read(info))) as z:
                for n in names:
                    try:
                        i=z.getinfo('assets/minecraft/textures/'+n+'.png')
                        if i.file_size>4*1024*1024:continue
                        with Image.open(io.BytesIO(z.read(i))) as im:
                            if im.width>2048 or im.height>2048:continue
                            images[n]=im.convert('RGBA')
                    except (OSError,KeyError,ValueError):pass
    except (OSError,KeyError,ValueError,zipfile.BadZipFile):pass
    return images

def panorama(art):
    faces=[art.get('gui/title/background/panorama_'+str(i)) for i in range(6)]
    if any(f is None for f in faces):return None
    faces=[f.resize((256,256),Image.Resampling.BILINEAR).convert('RGB') for f in faces];pix=[f.load() for f in faces]
    # Cylindrical projection of the four horizontal cube faces, with the vertical faces
    # used when a ray points above or below the cube's horizon.
    w,h=1200,320;out=Image.new('RGB',(w,h));dest=out.load()
    for x in range(w):
        a=x/w*2*math.pi;dx,dz=math.sin(a),math.cos(a)
        for y in range(h):
            dy=(.5-y/(h-1))*1.75;ax,ay,az=abs(dx),abs(dy),abs(dz)
            if ay>max(ax,az):i=4 if dy>0 else 5;u=dx/ay;v=dz/ay*(1 if dy>0 else -1)
            elif az>=ax:i=0 if dz>0 else 2;u=dx/az*(1 if dz>0 else -1);v=-dy/az
            else:i=1 if dx>0 else 3;u=-dz/ax*(1 if dx>0 else -1);v=-dy/ax
            dest[x,y]=pix[i][max(0,min(255,int((u+1)*127.5))),max(0,min(255,int((v+1)*127.5)))]
    return out.filter(ImageFilter.GaussianBlur(1.6))

def menu_logo(art):
    logo=art.get('gui/title/minecraft')
    if logo is None:return None
    logo=logo.resize((256,256),NEAREST);out=Image.new('RGBA',(310,44));out.paste(logo.crop((0,0,155,44)),(0,0));out.paste(logo.crop((0,45,155,89)),(155,0));return out

class JavaMenu:
    def __init__(self,launcher):
        self.launcher=launcher;self.window=tk.Toplevel(launcher.root);self.window.title('CubeFusion • Minecraft 1.8.9');self.window.geometry('800x560');self.window.minsize(560,440)
        self.canvas=tk.Canvas(self.window,bg='#202a2f',highlightthickness=0);self.canvas.pack(fill='both',expand=True)
        self.art=read_art(launcher.pack);self.pan=panorama(self.art);self.logo=menu_logo(self.art);self.phase=0;self.job=None;self.refs=[];self.buttons=[]
        self.window.protocol('WM_DELETE_WINDOW',self.close);self.window.bind('<Escape>',lambda e:self.close());self.canvas.bind('<Configure>',lambda e:self.draw());self.draw();self.animate()
    def close(self):
        if self.job:self.window.after_cancel(self.job);self.job=None
        self.window.destroy()
    def go(self,fn):self.close();fn()
    def tab(self,i):self.go(lambda:self.launcher.tabs.select(i))
    def animate(self):
        if self.pan:self.phase=(self.phase+2)%self.pan.width;self.draw()
        self.job=self.window.after(100,self.animate)
    def draw(self):
        c=self.canvas;w=max(1,c.winfo_width());h=max(1,c.winfo_height());
        if w<80 or h<80:return
        c.delete('all');self.refs=[]
        if self.pan:
            width= min(self.pan.width, max(180,int(self.pan.height*w/h)));p=Image.new('RGB',(self.pan.width*2,self.pan.height));p.paste(self.pan,(0,0));p.paste(self.pan,(self.pan.width,0));frame=p.crop((self.phase,0,self.phase+width,self.pan.height)).resize((w,h),Image.Resampling.BILINEAR);frame=Image.blend(frame,Image.new('RGB',(w,h),'#101820'),.25);self.image(frame,0,0,'nw')
        else:
            c.create_rectangle(0,0,w,h,fill='#25363e',outline='')
        if self.logo:self.image(self.logo.resize((min(465,int(w*.76)),int(min(465,int(w*.76))*44/310)),NEAREST),w/2,h*.17)
        else:c.create_text(w/2,h*.17,text='MINECRAFT MODE',fill='white',font=('TkDefaultFont',28,'bold'))
        c.create_text(w/2,h*.26,text='CubeFusion • Java 1.8.9',fill='#f7df64',font=('TkDefaultFont',12,'bold'))
        rows=[('Singleplayer',lambda:self.go(self.launcher.singleplayer)),('Multiplayer',lambda:self.go(self.launcher.java_servers)),('Options / account',lambda:self.tab(1)),('Resource packs',lambda:self.tab(2)),('Back to launcher',self.close)]
        start=h*.34;bw=min(360,int(w*.7));bh=36;sheet=self.art.get('gui/widgets');
        for i,(label,fn) in enumerate(rows):
            y=start+i*44;tag='button'+str(i)
            if sheet:
                # Native-size button strip from the imported sheet, scaled to menu size.
                im=sheet.resize((256,256),NEAREST).crop((0,66,200,86)).resize((bw,bh),NEAREST);self.image(im,w/2,y,tag=tag)
            else:c.create_rectangle(w/2-bw/2,y-bh/2,w/2+bw/2,y+bh/2,fill='#626c70',outline='#c0c4c7',tags=tag)
            c.create_text(w/2,y,text=label,fill='white',font=('TkDefaultFont',12,'bold'),tags=tag);c.tag_bind(tag,'<Button-1>',lambda e,f=fn:f());c.tag_bind(tag,'<Enter>',lambda e:c.configure(cursor='hand2'));c.tag_bind(tag,'<Leave>',lambda e:c.configure(cursor=''))
        c.create_text(12,h-14,text='Minecraft 1.8.9 compatibility • CubeFusion',anchor='sw',fill='white',font=('TkDefaultFont',9))
    def image(self,im,x,y,anchor='center',tag=''):
        image=ImageTk.PhotoImage(im,master=self.window);self.refs.append(image);self.canvas.create_image(x,y,image=image,anchor=anchor,tags=tag)
