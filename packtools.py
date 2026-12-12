"""Create a ClassiCube terrain atlas from a locally owned Java 1.8 pack or JAR."""
import io,json,pathlib,random,zipfile,hashlib
from PIL import Image,ImageDraw,ImageColor
from modelbake import compile_models
from assetvault import archive_resources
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
    if n.startswith('redstone_power_'):
        level=int(n.rsplit('_',1)[1]); im=Image.new('RGBA',(size,size));d=ImageDraw.Draw(im);d.line((0,size//2,size-1,size//2),fill=(76+179*level//15,0,0,255),width=max(1,size//8));return im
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

ALIASES={'stone_slab':'stone_slab_side','sandstone':'sandstone_normal','end_portal_frame_top':'endframe_top','podzol_top':'dirt_podzol_top','sapling_big_oak':'sapling_roofed_oak'}
def read_png(z,name):
    if not z:return None
    for prefix in ('assets/minecraft/textures/','textures/'):
        try:
            info=z.getinfo(prefix+name+'.png')
            if info.file_size>8*1024*1024:continue
            with Image.open(io.BytesIO(z.read(info))) as im:
                if im.width<1 or im.height<1 or im.width>1024 or im.height>16384:continue
                return im.convert('RGBA')
        except (KeyError,OSError,ValueError):pass
    return None

def read_texture(z,n,category="blocks"):
    if not z:return None
    if category=='blocks' and n.startswith('redstone_power_'):
        level=int(n.rsplit('_',1)[1]); im=read_texture(z,'redstone_dust_line')
        if im is None:return None
        from PIL import ImageChops
        alpha=im.getchannel('A');factor=level/15;rgb=(int(76+179*factor),int(max(0,factor*factor*.7-.5)*255),int(max(0,factor*factor*.6-.7)*255)); out=ImageChops.multiply(im.convert('RGB'),Image.new('RGB',im.size,rgb)).convert('RGBA');out.putalpha(alpha);return out
    if category=='blocks':
        n=ALIASES.get(n,n)
        if n in ('chest_top','chest_side'):
            chest=read_png(z,'entity/chest/normal')
            if chest is not None:
                chest=chest.resize((64,64),Image.Resampling.NEAREST)
                if n=='chest_top':return chest.crop((14,0,28,14))
                out=Image.new('RGBA',(14,14));out.paste(chest.crop((14,14,28,19)),(0,0));out.paste(chest.crop((14,34,28,44)),(0,4));return out
        if n=='barrier':return read_png(z,'items/barrier')
    candidates=[f'assets/minecraft/textures/{category}/{n}.png',f'textures/{category}/{n}.png']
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

# Java 1.8 item names. Real textures are read only from a user-selected pack.
ITEM_TEXTURES={256:'iron_shovel',257:'iron_pickaxe',258:'iron_axe',259:'flint_and_steel',260:'apple',261:'bow_standby',262:'arrow',263:'coal',264:'diamond',265:'iron_ingot',266:'gold_ingot',267:'iron_sword',268:'wood_sword',269:'wood_shovel',270:'wood_pickaxe',271:'wood_axe',272:'stone_sword',273:'stone_shovel',274:'stone_pickaxe',275:'stone_axe',276:'diamond_sword',277:'diamond_shovel',278:'diamond_pickaxe',279:'diamond_axe',280:'stick',281:'bowl',282:'mushroom_stew',283:'gold_sword',284:'gold_shovel',285:'gold_pickaxe',286:'gold_axe',287:'string',288:'feather',289:'gunpowder',290:'wood_hoe',291:'stone_hoe',292:'iron_hoe',293:'diamond_hoe',294:'gold_hoe',295:'seeds_wheat',296:'wheat',297:'bread',318:'flint',319:'porkchop_raw',320:'porkchop_cooked',321:'painting',322:'apple_golden',323:'sign',324:'door_wood',325:'bucket_empty',326:'bucket_water',327:'bucket_lava',328:'minecart_normal',329:'saddle',330:'door_iron',331:'redstone_dust',332:'snowball',333:'boat',334:'leather',335:'bucket_milk',336:'brick',337:'clay_ball',338:'reeds',339:'paper',340:'book_normal',341:'slimeball',342:'minecart_chest',343:'minecart_furnace',344:'egg',345:'compass',346:'fishing_rod_uncast',347:'clock',348:'glowstone_dust',349:'fish_cod_raw',350:'fish_cod_cooked',351:'dye_powder_black',352:'bone',353:'sugar',354:'cake',355:'bed',356:'repeater',357:'cookie',358:'map_filled',359:'shears',360:'melon',361:'seeds_pumpkin',362:'seeds_melon',363:'beef_raw',364:'beef_cooked',365:'chicken_raw',366:'chicken_cooked',367:'rotten_flesh',368:'ender_pearl',369:'blaze_rod',370:'ghast_tear',371:'gold_nugget',372:'nether_wart',373:'potion_bottle_drinkable',374:'potion_bottle_empty',375:'spider_eye',376:'spider_eye_fermented',377:'blaze_powder',378:'magma_cream',379:'brewing_stand',380:'cauldron',381:'ender_eye',382:'melon_speckled',383:'spawn_egg',384:'experience_bottle',385:'fireball',386:'book_writable',387:'book_written',388:'emerald',389:'item_frame',390:'flower_pot',391:'carrot',392:'potato',393:'potato_baked',394:'potato_poisonous',395:'map_empty',396:'carrot_golden',397:'skull_skeleton',398:'carrot_on_a_stick',399:'nether_star',400:'pumpkin_pie',401:'fireworks',402:'fireworks_charge',403:'book_enchanted',404:'comparator',405:'netherbrick',406:'quartz',407:'minecart_tnt',408:'minecart_hopper',409:'prismarine_shard',410:'prismarine_crystals',411:'rabbit_raw',412:'rabbit_cooked',413:'rabbit_stew',414:'rabbit_foot',415:'rabbit_hide',416:'armor_stand',417:'horse_armor_iron',418:'horse_armor_gold',419:'horse_armor_diamond',420:'lead',421:'name_tag',422:'minecart_command_block',423:'mutton_raw',424:'mutton_cooked',425:'banner_base',427:'door_spruce',428:'door_birch',429:'door_jungle',430:'door_acacia',431:'door_dark_oak'}
for base,material in [(298,'leather'),(302,'chainmail'),(306,'iron'),(310,'diamond'),(314,'gold')]:
    for i,part in enumerate(['helmet','chestplate','leggings','boots']):ITEM_TEXTURES[base+i]=material+'_'+part

def item_atlas(z):
    atlas=Image.new('RGBA',(512,256));found=0
    for item,n in ITEM_TEXTURES.items():
        im=read_texture(z,n,'items')
        if im is None:continue # native UI uses a name fallback instead of fake item art
        found+=1;atlas.paste(im.resize((16,16),Image.Resampling.NEAREST),((item%32)*16,(item//32)*16))
    return atlas,found

def gui_images(z):
    # Minecraft's supplied 256x256 sprite sheets are retained only in a user's local pack.
    mapping={'fusion-widgets.png':'gui/widgets','fusion-icons.png':'gui/icons','fusion-inventory.png':'gui/container/inventory','fusion-crafting.png':'gui/container/crafting_table','fusion-chest.png':'gui/container/generic_54','fusion-furnace.png':'gui/container/furnace',**{'fusion-'+n+'.png':'gui/container/'+n for n in ('dispenser','hopper','brewing_stand','enchanting_table','anvil','villager','beacon','horse')}}
    for dest,src in mapping.items():
        im=read_png(z,src)
        if im is None:continue
        im=im.resize((256,256),Image.Resampling.NEAREST)
        buf=io.BytesIO();im.save(buf,format='PNG');yield dest,buf.getvalue()
        # The standard CC GUI button sheet uses the same button UVs as Java widgets.
        if dest=='fusion-widgets.png':yield 'gui.png',buf.getvalue()
        if dest=='fusion-icons.png':yield 'icons.png',buf.getvalue()

def java_font(z, mapping_path):
    if not z:return None
    ascii_img=read_png(z,'font/ascii')
    if ascii_img is None:return None
    ascii_img=ascii_img.resize((256,256),Image.Resampling.NEAREST)
    table=json.loads(pathlib.Path(mapping_path).read_text(encoding='utf-8'));out=Image.new('RGBA',(256,256));pages={}
    for i,cp in enumerate(table):
        if 32<=cp<127:
            glyph=ascii_img.crop(((cp%16)*16,(cp//16)*16,(cp%16+1)*16,(cp//16+1)*16))
        else:
            pg=cp>>8
            if pg not in pages:pages[pg]=read_png(z,'font/unicode_page_%02x'%pg)
            page=pages[pg]
            if page is None:continue
            page=page.resize((256,256),Image.Resampling.NEAREST);v=cp&255
            glyph=page.crop(((v%16)*16,(v//16)*16,(v%16+1)*16,(v//16+1)*16))
            box=glyph.getbbox()
            if box:glyph=glyph.crop((box[0],0,box[2],16))
        out.paste(glyph,((i%16)*16,(i//16)*16))
    b=io.BytesIO();out.save(b,format='PNG');return b.getvalue()

def animations(z,cat,size):
    # Classic renderer supports horizontal strips and a fixed frame interval.
    if not z:return None
    rows=[]
    for i,name in enumerate(cat['tiles']):
        name=ALIASES.get(name,name);im=read_png(z,'blocks/'+name)
        if im is None or im.height<=im.width or im.height%im.width:continue
        n=min(64,im.height//im.width);meta=None
        for prefix in ('assets/minecraft/textures/','textures/'):
            try:meta=json.loads(z.read(prefix+'blocks/'+name+'.png.mcmeta')).get('animation',{});break
            except (KeyError,ValueError,TypeError):pass
        if not isinstance(meta,dict):continue
        order=meta.get('frames',list(range(n)))
        if not isinstance(order,list):continue
        order=[f.get('index') if isinstance(f,dict) else f for f in order][:64];order=[f for f in order if isinstance(f,int) and 0<=f<n]
        if len(order)<2:continue
        delay=meta.get('frametime',1);delay=max(0,min(65535,int(delay)-1)) if isinstance(delay,(int,float)) else 0
        rows.append((i,im,order,delay))
    if not rows:return None
    atlas=Image.new('RGBA',(max(len(r[2]) for r in rows)*size,len(rows)*size));desc=[]
    for y,(i,im,order,delay) in enumerate(rows):
        for x,f in enumerate(order):atlas.paste(im.crop((0,f*im.width,im.width,(f+1)*im.width)).resize((size,size),Image.Resampling.NEAREST),(x*size,y*size))
        desc.append(f'{i%16} {i//16} 0 {y*size} {size} {len(order)} {delay}')
    b=io.BytesIO();atlas.save(b,format='PNG');return b.getvalue(),('\n'.join(desc)+'\n').encode()

def entity_images(z):
    mapping={'cow.png':'entity/cow/cow','char.png':'entity/steve','chicken.png':'entity/chicken','creeper.png':'entity/creeper/creeper','pig.png':'entity/pig/pig','sheep.png':'entity/sheep/sheep','sheep_fur.png':'entity/sheep/sheep_fur','skeleton.png':'entity/skeleton/skeleton','spider.png':'entity/spider/spider','zombie.png':'entity/zombie/zombie'}
    for dest,source in mapping.items():
        im=read_png(z,source)
        if im is None and dest=='cow.png':
            im=Image.new('RGBA',(64,32),'#e5d9bf');d=ImageDraw.Draw(im);d.rectangle((0,0,15,8),fill='#4d392b');d.rectangle((30,10,45,22),fill='#544338');d.rectangle((3,5,5,6),fill='#252525');d.rectangle((10,5,12,6),fill='#252525')
        if im is None:continue
        buf=io.BytesIO();im.save(buf,format='PNG');yield dest,buf.getvalue()

def banner_masks(z):
    import base64
    masks={}
    if not z:return masks
    prefix='assets/minecraft/textures/entity/banner/'
    for name in z.namelist():
        if not name.startswith(prefix) or not name.endswith('.png'):continue
        im=read_png(z,'entity/banner/'+pathlib.PurePosixPath(name).stem)
        if im is None:continue
        # Vanilla model cloth broad face is the 20x40 rectangle at (1,1).
        im=im.resize((64,64),Image.Resampling.NEAREST).crop((1,1,21,41)).resize((32,64),Image.Resampling.NEAREST)
        masks[pathlib.PurePosixPath(name).stem]=base64.b64encode(im.getchannel('A').tobytes()).decode('ascii')
    return masks

def environment_images(z):
    for name in ('clouds','rain','snow'):
        im=read_png(z,'environment/'+name)
        if im is None:continue
        b=io.BytesIO();im.save(b,format='PNG');yield name+'.png',b.getvalue()

def convert(catalog_path,output,source=None,size=16):
    cat=json.loads(pathlib.Path(catalog_path).read_text());atlas=Image.new('RGBA',(size*16,size*(32 if len(cat['tiles'])>256 else 16)));found=0
    z=zipfile.ZipFile(source) if source else None
    try:
        for i,n in enumerate(cat['tiles']):
            im=read_texture(z,n)
            if im is not None:
                found+=1;im=im.resize((size,size),Image.Resampling.NEAREST)
                if n=='grass_top' or n.startswith('leaves_') or n in ('tallgrass','vine','fern','waterlily'):
                    # Java uses biome tint on grayscale foliage; approximate fixed temperate tint.
                    from PIL import ImageChops
                    alpha=im.getchannel('A');im=ImageChops.multiply(im.convert('RGB'),Image.new('RGB',im.size,'#83bc59')).convert('RGBA');im.putalpha(alpha)
            else:im=original(n,size)
            atlas.paste(im,((i%16)*size,(i//16)*size))
        baked,extra=compile_models(z,cat,read_texture)
        for i,(_,im) in enumerate(extra,len(cat["tiles"])):
            atlas.paste(im.resize((size,size),Image.Resampling.NEAREST),((i%16)*size,(i//16)*size))
        items,item_found=item_atlas(z)
        if source and not found and not item_found:raise ValueError('No supported Java 1.8 textures found in this ZIP/JAR')
        buf=io.BytesIO();atlas.save(buf,format='PNG');output=pathlib.Path(output);output.parent.mkdir(parents=True,exist_ok=True)
        item_buf=io.BytesIO();items.save(item_buf,format='PNG')
        vault,manifest=archive_resources(z)
        with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as out:
            out.writestr('terrain.png',buf.getvalue());out.writestr('fusion-items.png',item_buf.getvalue())
            if baked:out.writestr('fusion-models.bin',baked)
            for name,data in gui_images(z):out.writestr(name,data)
            font=java_font(z,pathlib.Path(catalog_path).resolve().with_name('cp437.json'))
            if font:out.writestr('default.png',font)
            anim=animations(z,cat,size)
            if anim:out.writestr('animations.png',anim[0]);out.writestr('animations.txt',anim[1])
            out.writestr('fusion-banner-masks.json',json.dumps(banner_masks(z)))
            for name,data in entity_images(z):out.writestr(name,data)
            for name,data in environment_images(z):out.writestr(name,data)
            if vault:
                out.writestr('fusion-java-assets.zip',vault)
                out.writestr('fusion-assets-manifest.json',json.dumps(manifest,separators=(',',':')))
        return found,len(cat['tiles'])
    finally:
        if z:z.close()
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('--source');a.add_argument('--output',default=str(BASE/'assets/default-pack.zip'));a.add_argument('--size',type=int,choices=[16,32,64],default=16);p=a.parse_args();print(convert(BASE/'assets/catalog.json',p.output,p.source,p.size))
