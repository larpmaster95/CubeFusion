"""Create a ClassiCube terrain atlas from a locally owned Java 1.8 pack or JAR."""
import io,json,pathlib,random,zipfile,hashlib
from PIL import Image,ImageDraw,ImageColor
BASE=pathlib.Path(__file__).resolve().parent
COLORS={'white':'#dededc','orange':'#da782a','magenta':'#bb4da8','light_blue':'#62acd9','yellow':'#d8bd34','lime':'#72af30','pink':'#dc82a4','gray':'#42474b','silver':'#90928c','cyan':'#36888c','purple':'#8250ad','blue':'#414da5','brown':'#6b4933','green':'#506c2e','red':'#a43837','black':'#24262a'}
def base_color(n):
    for prefix in ('wool_colored_','hardened_clay_stained_','glass_'):
        if n.startswith(prefix) and n[len(prefix):] in COLORS:return COLORS[n[len(prefix):]]
    if any(x in n for x in ('grass','leaves','sapling','cactus','slime','emerald')):return '#679345'
    if 'water' in n or 'lapis' in n:return '#426bba'
    if 'lava' in n or 'redstone' in n:return '#b84f26'
    if 'diamond' in n or 'ice' in n:return '#79cddd'
    if any(x in n for x in ('wood','planks','log','door','bed','chest','crafting','bookshelf','ladder')):return '#9e7549'
    if 'sand' in n or 'gold' in n or 'glowstone' in n:return '#d2bc75'
    if 'dirt' in n or 'soul' in n or 'farmland' in n:return '#79523c'
    if 'brick' in n or 'netherrack' in n or 'clay' in n:return '#97605a'
    if 'snow' in n or 'quartz' in n or 'lantern' in n:return '#d6e0e4'
    if 'obsidian' in n or 'bedrock' in n:return '#393440'
    return '#8a8e91'
def original(n,size=16):
    rgb=ImageColor.getrgb(base_color(n));rng=random.Random(n);im=Image.new('RGBA',(size,size));pix=im.load()
    for y in range(size):
        for x in range(size):
            v=rng.randrange(-15,16);pix[x,y]=tuple(max(0,min(255,c+v)) for c in rgb)+(255,)
    d=ImageDraw.Draw(im)
    if 'glass' in n or 'ice' in n:
        im=Image.new('RGBA',(size,size),(*rgb,75 if 'glass' in n else 160));d=ImageDraw.Draw(im);d.rectangle((0,0,size-1,size-1),outline=(*rgb,230),width=max(1,size//16));d.line((2,size-4,size-4,2),fill=(235,250,255,130))
    elif 'planks' in n or 'door' in n or 'chest' in n:
        for y in range(0,size,max(1,size//4)):d.line((0,y,size,y),fill=(65,43,26,255))
        if 'door' in n:d.rectangle((size*3//4,size//2,size*7//8,size*5//8),fill=(225,195,105,255))
    elif 'bed_' in n:
        d.rectangle((0,0,size-1,size-1),fill='#a83b40');d.rectangle((0,0,size-1,size//3),fill='#ece6d6' if 'head' in n else '#a83b40')
    elif n in ('ladder','web','iron_bars','torch_on','tallgrass','flower_rose','flower_dandelion') or 'sapling' in n:
        im=Image.new('RGBA',(size,size));d=ImageDraw.Draw(im);d.line((size//2,size-1,size//2,2),fill=(*rgb,255),width=max(2,size//5));d.line((2,size//2,size-3,size//2),fill=(*rgb,255),width=2)
    return im

def read_texture(z,n):
    if not z:return None
    candidates=[f'assets/minecraft/textures/blocks/{n}.png',f'textures/blocks/{n}.png']
    for name in candidates:
        try:
            info=z.getinfo(name)
            if info.file_size>8*1024*1024:continue
            with Image.open(io.BytesIO(z.read(info))) as im:
                if im.width>1024 or im.height>16384 or im.width<1:continue
                # Animated strips: first square frame. Pack can be higher resolution.
                return im.convert('RGBA').crop((0,0,im.width,min(im.width,im.height)))
        except (KeyError,OSError,ValueError):pass
    return None

def convert(catalog_path,output,source=None,size=16):
    cat=json.loads(pathlib.Path(catalog_path).read_text());atlas=Image.new('RGBA',(size*16,size*16));found=0
    z=zipfile.ZipFile(source) if source else None
    try:
        for i,n in enumerate(cat['tiles']):
            im=read_texture(z,n)
            if im is not None:
                found+=1;im=im.resize((size,size),Image.Resampling.NEAREST)
                if n in ('grass_top','leaves_oak','tallgrass'):
                    # Java uses biome tint on grayscale foliage; approximate fixed temperate tint.
                    from PIL import ImageChops
                    alpha=im.getchannel('A');im=ImageChops.multiply(im.convert('RGB'),Image.new('RGB',im.size,'#83bc59')).convert('RGBA');im.putalpha(alpha)
            else:im=original(n,size)
            atlas.paste(im,((i%16)*size,(i//16)*size))
        if source and not found:raise ValueError('No supported Java 1.8 block textures found in this ZIP/JAR')
        buf=io.BytesIO();atlas.save(buf,format='PNG');output=pathlib.Path(output);output.parent.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as out:out.writestr('terrain.png',buf.getvalue())
        return found,len(cat['tiles'])
    finally:
        if z:z.close()
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('--source');a.add_argument('--output',default=str(BASE/'assets/default-pack.zip'));a.add_argument('--size',type=int,choices=[16,32,64],default=16);p=a.parse_args();print(convert(BASE/'assets/catalog.json',p.output,p.source,p.size))
