"""Bake locally supplied Java 1.8 JSON block models into native mesh quads.
No game assets are distributed. Unsupported states retain the built-in mesh.
"""
import json, math, struct
PREFIX='assets/minecraft/'
# Metadata-derived properties. Neighbor-derived states and tile entities use native fallbacks.
FACING=['south','west','north','east']; WALL={2:'north',3:'south',4:'west',5:'east'}
RAIL=['north_south','east_west','ascending_east','ascending_west','ascending_north','ascending_south','south_east','south_west','north_west','north_east']
SIMPLE={116:'enchanting_table',111:'waterlily',30:'web',32:'dead_bush',37:'dandelion',39:'brown_mushroom',40:'red_mushroom',81:'cactus',83:'reeds',122:'dragon_egg',138:'beacon',52:'mob_spawner'}
STAIRS={53:'oak',67:'stone',108:'brick',109:'stone_brick',114:'nether_brick',128:'sandstone',134:'spruce',135:'birch',136:'jungle',156:'quartz',163:'acacia',164:'dark_oak',180:'red_sandstone'}
def state(id,m):
    b=lambda v:'true' if v else 'false'
    if id in SIMPLE:return SIMPLE[id],'normal'
    if id in (50,75,76):return {50:'torch',75:'unlit_redstone_torch',76:'redstone_torch'}[id],'facing='+{1:'east',2:'west',3:'south',4:'north'}.get(m,'up')
    if id==65:return 'ladder','facing='+WALL.get(m&7,'north')
    if id==69:return 'lever',f'facing={ ["down_x","east","west","south","north","up_z","up_x","down_z"][m&7]},powered={b(m&8)}'
    if id in (77,143):return ('stone_button' if id==77 else 'wooden_button'),f'facing={ {0:"down",1:"east",2:"west",3:"south",4:"north",5:"up"}.get(m&7,"up")},powered={b(m&8)}'
    if id in (70,72):return ('stone_pressure_plate' if id==70 else 'wooden_pressure_plate'),'powered='+b(m&1)
    if id in (147,148):return ('light_weighted_pressure_plate' if id==147 else 'heavy_weighted_pressure_plate'),f'power={m}'
    if id in (27,28,66,157):return {27:'golden_rail',28:'detector_rail',66:'rail',157:'activator_rail'}[id],('' if id==66 else 'powered='+b(m&8)+',')+'shape='+RAIL[min(m if id==66 else m&7,9 if id==66 else 5)]
    if id in (93,94):return ('unpowered_repeater' if id==93 else 'powered_repeater'),f'delay={1+(m>>2)},facing={FACING[m&3]},locked=false'
    if id in (149,150):return ('unpowered_comparator' if id==149 else 'powered_comparator'),f'facing={FACING[m&3]},mode={"subtract" if m&4 else "compare"},powered={b(m&8)}'
    if id in (96,167):return ('trapdoor' if id==96 else 'iron_trapdoor'),f'facing={ ["north","south","west","east"][m&3]},half={"top" if m&8 else "bottom"},open={b(m&4)}'
    if id==117:return 'brewing_stand',','.join(f'has_bottle_{i}={b(m&(1<<i))}' for i in range(3))
    if id==118:return 'cauldron',f'level={min(m,3)}'
    if id==140:return 'flower_pot','contents=empty'
    if id==154:return 'hopper','facing='+WALL.get(m&7,'down')
    if id==145:return 'anvil',f'damage={min(2,m>>2)},facing={FACING[m&3]}'
    if id==92:return 'cake',f'bites={min(6,m)}'
    if id==78:return 'snow_layer',f'layers={1+(m&7)}'
    if id in STAIRS:return STAIRS[id]+'_stairs',f'facing={ ["east","west","south","north"][m&3]},half={"top" if m&4 else "bottom"},shape=straight'
    if id in (107,183,184,185,186,187):return {107:'fence_gate',183:'spruce_fence_gate',184:'birch_fence_gate',185:'jungle_fence_gate',186:'dark_oak_fence_gate',187:'acacia_fence_gate'}[id],f'facing={FACING[m&3]},in_wall=false,open={b(m&4)}'
    if id in (59,141,142,115):return {59:'wheat',141:'carrots',142:'potatoes',115:'nether_wart'}[id],f'age={min(m,3 if id==115 else 7)}'
    if id==127:return 'cocoa',f'age={min(2,m>>2)},facing={FACING[m&3]}'
    if id in (29,33,34):
        facing={0:'down',1:'up',**WALL}.get(m&7,'up')
        if id==34:return 'piston_head',f'facing={facing},short=false,type={"sticky" if m&8 else "normal"}'
        return ('sticky_piston' if id==29 else 'piston'),f'extended={b(m&8)},facing={facing}'
    if id in (86,91):return ('pumpkin' if id==86 else 'lit_pumpkin'),'facing='+FACING[m&3]
    if id in (151,178):return ('daylight_detector' if id==151 else 'daylight_detector_inverted'),f'power={m}'
    if id==120:return 'end_portal_frame',f'eye={b(m&4)},facing={FACING[m&3]}'
    if id==60:return 'farmland','moisture='+str(m&7)
    if id==31:return ['dead_bush','tall_grass','fern'][min(m,2)],'normal'
    if id==38:return ['poppy','blue_orchid','allium','houstonia','red_tulip','orange_tulip','white_tulip','pink_tulip','oxeye_daisy'][min(m,8)],'normal'
    if id==6:return ['oak','spruce','birch','jungle','acacia','dark_oak'][min(m&7,5)]+'_sapling',f'stage={int(bool(m&8))}'
    if id==171:return ['white','orange','magenta','light_blue','yellow','lime','pink','gray','silver','cyan','purple','blue','brown','green','red','black'][m]+'_carpet','normal'
    if id in (44,126,182):
        n=['stone','sandstone','wood_old','cobblestone','brick','stone_brick','nether_brick','quartz'][m&7] if id==44 else ['oak','spruce','birch','jungle','acacia','dark_oak'][min(m&7,5)] if id==126 else 'red_sandstone'
        return n+'_slab','half='+('top' if m&8 else 'bottom')
    if id==175:return ['sunflower','syringa','double_grass','double_fern','double_rose','paeonia'][min(m&7,5)],'half='+('upper' if m&8 else 'lower')
    # Redstone wire, panes, fences, doors and tile entities require neighbor/extra data.
    return None

def resource(z,folder,name):
    name=name.removeprefix('minecraft:')
    if '..' in name or ':' in name or len(name)>160:raise ValueError('Unsupported model resource')
    for p in (PREFIX, ''):
        try:
            info=z.getinfo(p+folder+'/'+name+'.json')
            if info.file_size>256*1024:raise ValueError('Oversize model')
            return json.loads(z.read(info))
        except KeyError:pass
    raise KeyError(name)
def resolve(z,name,depth=0):
    if depth>16:raise ValueError('Model parent cycle')
    name=name.removeprefix('minecraft:'); name=name if '/' in name else 'block/'+name
    v=resource(z,'models',name); parent=resolve(z,v['parent'],depth+1) if 'parent' in v else {}
    return {**parent,**v,'textures':{**parent.get('textures',{}),**v.get('textures',{})}}
def texture(model,key):
    for _ in range(16):
        if not key.startswith('#'):break
        key=model['textures'][key[1:]]
    key=key.removeprefix('minecraft:')
    if not key.startswith('blocks/'):raise ValueError('Not a terrain texture')
    return key[7:]
def rotate(p,axis,angle,origin,rescale=False):
    v=[p[i]-origin[i] for i in range(3)]; a,b={'x':(1,2),'y':(2,0),'z':(0,1)}[axis]; c,s=math.cos(math.radians(angle)),math.sin(math.radians(angle)); x,y=v[a],v[b]; scale=1/max(.1,abs(c)) if rescale else 1
    v[a]=(x*c-y*s)*scale;v[b]=(x*s+y*c)*scale
    return [v[i]+origin[i] for i in range(3)]
def bake(z,variant,tile):
    if isinstance(variant,list):variant=variant[0] # deterministic representative of weighted variants
    model=resolve(z,variant['model']);out=[]
    if not model.get('elements') or len(model['elements'])>32:raise ValueError('Unsupported model')
    for el in model['elements']:
        x,y,z0=map(float,el['from']);X,Y,Z=map(float,el['to']); rot=el.get('rotation')
        faces={
         'west':([(x,Y,Z),(x,Y,z0),(x,y,z0),(x,y,Z)],[z0,16-Y,Z,16-y]),
         'east':([(X,Y,z0),(X,Y,Z),(X,y,Z),(X,y,z0)],[16-Z,16-Y,16-z0,16-y]),
         'north':([(x,Y,z0),(X,Y,z0),(X,y,z0),(x,y,z0)],[16-X,16-Y,16-x,16-y]),
         'south':([(X,Y,Z),(x,Y,Z),(x,y,Z),(X,y,Z)],[x,16-Y,X,16-y]),
         'down':([(x,y,Z),(x,y,z0),(X,y,z0),(X,y,Z)],[x,16-Z,X,16-z0]),
         'up':([(x,Y,z0),(x,Y,Z),(X,Y,Z),(X,Y,z0)],[x,z0,X,Z])}
        # Positions follow the native outward winding. UVs are paired per face.
        for name,f in el.get('faces',{}).items():
            pts,uv=faces[name];u,v,U,V=map(float,f.get('uv',uv)); tex=tile(texture(model,f['texture']))
            uvpts=[(U,v),(u,v),(u,V),(U,V)] if name in ('west','east','north','south') else ([(u,V),(u,v),(U,v),(U,V)] if name=='down' else [(u,v),(u,V),(U,V),(U,v)])
            n=(int(f.get('rotation',0))//90)%4;uvpts=uvpts[n:]+uvpts[:n]
            if rot:pts=[rotate(p,rot['axis'],float(rot['angle']),rot['origin'],rot.get('rescale',False)) for p in pts]
            for ax in ('x','y'):
                if variant.get(ax):pts=[rotate(p,ax,-float(variant[ax]),[8,8,8]) for p in pts]
            p,q,r=pts[:3];a=[q[i]-p[i] for i in range(3)];b=[r[i]-p[i] for i in range(3)];normal=[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];axis=max(range(3),key=lambda i:abs(normal[i]));face={0:0,1:4,2:2}[axis]+int(normal[axis]>0)
            vals=[round(t*256/16) for p,uv in zip(pts,uvpts) for t in (*p,*uv)]
            if not all(-512<=v<=768 for v in vals):raise ValueError('Model outside supported limits')
            out.append(struct.pack('<HBB20h',tex,face,0,*vals))
    if not out or len(out)>96:raise ValueError('Too many model faces')
    return b''.join(out)
def compile_models(z,cat,read_texture):
    if not z:return b'',[]
    tiles=list(cat['tiles']);extra=[];records=[]
    def tile(n):
        if n not in tiles:
            if len(tiles)>=512:raise ValueError('Atlas full')
            im=read_texture(z,n)
            if im is None:raise ValueError('Missing texture')
            tiles.append(n);extra.append((n,im))
        return tiles.index(n)
    for d in cat['blocks']:
        if d['mc'] is None:continue
        m=(d['meta'] or [0])[0];s=state(d['mc'],m)
        if not s:continue
        try:
            variants=resource(z,'blockstates',s[0])['variants'];v=variants[s[1]]; data=bake(z,v,tile)
            records.append(struct.pack('<HH',d['id'],len(data)//44)+data)
        except (KeyError,ValueError,TypeError,OverflowError,struct.error,IndexError):continue
    return b'CFM1'+struct.pack('<H',len(records))+b''.join(records),extra
