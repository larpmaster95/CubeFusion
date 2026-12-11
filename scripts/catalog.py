"""Generate the finite CPE palette. Source textures are user-supplied, not redistributed."""
import json,pathlib
R=pathlib.Path(__file__).resolve().parents[1]; defs=[]; tiles=[]; next_id=66

def tile(s):
    if s not in tiles: tiles.append(s)
    return tiles.index(s)
def add(mc,meta,name,tex,*,cid=None,box=(0,0,0,16,16,16),collision=2,draw=0,sprite=False,bright=0):
    global next_id
    if cid is None: cid=next_id;next_id+=1
    if next_id>256: raise ValueError('palette exhausted')
    t=[tex]*6 if isinstance(tex,str) else ([tex[0]]+[tex[1]]*4+[tex[2]] if len(tex)==3 else tex)
    defs.append(dict(id=cid,mc=mc,meta=meta,name=name,textures=[tile(x) for x in t],box=box,collision=collision,draw=draw,sprite=sprite,bright=bright))
for mc,name,tex in [(1,'Stone','stone'),(2,'Grass',['grass_top','grass_side','dirt']),(3,'Dirt','dirt'),(4,'Cobblestone','cobblestone'),(5,'Oak Planks','planks_oak'),(6,'Oak Sapling','sapling_oak'),(7,'Bedrock','bedrock'),(8,'Flowing Water','water_flow'),(9,'Water','water_still'),(10,'Flowing Lava','lava_flow'),(11,'Lava','lava_still'),(12,'Sand','sand'),(13,'Gravel','gravel'),(14,'Gold Ore','gold_ore'),(15,'Iron Ore','iron_ore'),(16,'Coal Ore','coal_ore'),(17,'Oak Log',['log_oak_top','log_oak','log_oak_top']),(18,'Oak Leaves','leaves_oak'),(20,'Glass','glass')]:
    add(mc,None,name,tex,cid=mc,collision=0 if mc==6 else 5 if mc in (8,9) else 6 if mc in (10,11) else 2,draw=1 if mc in (6,20) else 2 if mc==18 else 3 if mc in (8,9) else 0,sprite=mc==6,bright=int(mc in (10,11)))
colors=['white','orange','magenta','light_blue','yellow','lime','pink','gray','silver','cyan','purple','blue','brown','green','red','black']
for i,c in enumerate(colors):
    add(35,[i],c.title()+' Wool','wool_colored_'+c)
    add(159,[i],c.title()+' Clay','hardened_clay_stained_'+c)
    add(95,[i],c.title()+' Glass','glass_'+c,draw=3)
for i,s in enumerate(['oak','spruce','birch','jungle','acacia','big_oak']):
    if i:add(5,[i],s.title()+' Planks','planks_'+s)
    mc=17 if i<4 else 162; v=i if i<4 else i-4
    for axis in (0,4,8):
        if i==0 and axis==0:continue
        side='log_'+s;end=side+'_top';t=[end,side,side,side,side,end] if axis==0 else [side,end,end,side,side,side] if axis==4 else [side,side,side,end,end,side]
        add(mc,[v+axis],s.title()+' Log',t)
for i,t in enumerate(['stone_slab','sandstone','planks_oak','cobblestone','brick','stonebrick','nether_brick','quartz_block_side']):
    for top in (0,8):add(44,[i+top],t.replace('_',' ').title()+' Slab',t,box=(0,8 if top else 0,0,16,16 if top else 8,16))
for i,s in enumerate(['oak','spruce','birch','jungle','acacia','big_oak']):
    for top in (0,8):add(126,[i+top],s.title()+' Slab','planks_'+s,box=(0,8 if top else 0,0,16,16 if top else 8,16))
# A CPE block is a single cuboid, so orientation is represented by separate IDs.
for mc,name,tex in [(64,'Oak Door','door_wood'),(71,'Iron Door','door_iron')]:
    for upper in (0,8):
        for orientation in range(4):
            # Upper half lacks lower orientation in MC metadata: closed orientation fallback.
            ms=[upper+orientation] if not upper else list(range(8,16)) if orientation==0 else []
            if not ms:continue
            bounds=[(0,0,0,3,16,16),(0,0,0,16,16,3),(13,0,0,16,16,16),(0,0,13,16,16,16)][orientation]
            add(mc,ms,name+(' Upper' if upper else ' Lower'),tex+('_upper' if upper else '_lower'),box=bounds,draw=1)
    for orientation in range(4):
        bounds=[(0,0,0,16,16,3),(13,0,0,16,16,16),(0,0,13,16,16,16),(0,0,0,3,16,16)][orientation]
        add(mc,[4+orientation],name+' Open',tex+'_lower',box=bounds,draw=1)
for upper in (0,8):
    add(26,list(range(upper,upper+8)), 'Bed Head' if upper else 'Bed Foot',['bed_head_top' if upper else 'bed_feet_top','bed_head_side' if upper else 'bed_feet_side','planks_oak'],box=(0,0,0,16,9,16))
for i in range(8):add(78,[i],f'Snow {i+1}','snow',box=(0,0,0,16,(i+1)*2,16))
for mc,name,tex,box,collision,draw,sprite in [
 (21,'Lapis Ore','lapis_ore',None,2,0,False),(22,'Lapis Block','lapis_block',None,2,0,False),(24,'Sandstone',['sandstone_top','sandstone_normal','sandstone_bottom'],None,2,0,False),(30,'Cobweb','web',None,0,1,True),(31,'Tall Grass','tallgrass',None,0,1,True),(37,'Dandelion','flower_dandelion',None,0,1,True),(38,'Poppy','flower_rose',None,0,1,True),(41,'Gold Block','gold_block',None,2,0,False),(42,'Iron Block','iron_block',None,2,0,False),(45,'Bricks','brick',None,2,0,False),(46,'TNT',['tnt_top','tnt_side','tnt_bottom'],None,2,0,False),(47,'Bookshelf',['planks_oak','bookshelf','planks_oak'],None,2,0,False),(48,'Mossy Cobblestone','cobblestone_mossy',None,2,0,False),(49,'Obsidian','obsidian',None,2,0,False),(50,'Torch','torch_on',(6,0,6,10,10,10),0,1,False),(54,'Chest',['chest_top','chest_side','chest_top'],(1,0,1,15,14,15),2,0,False),(56,'Diamond Ore','diamond_ore',None,2,0,False),(57,'Diamond Block','diamond_block',None,2,0,False),(58,'Crafting Table',['crafting_table_top','crafting_table_side','planks_oak'],None,2,0,False),(60,'Farmland',['farmland_dry','dirt','dirt'],(0,0,0,16,15,16),2,0,False),(61,'Furnace',['furnace_top','furnace_side','furnace_top'],None,2,0,False),(65,'Ladder','ladder',(0,0,0,16,16,2),7,1,False),(79,'Ice','ice',None,3,3,False),(80,'Snow Block','snow',None,2,0,False),(81,'Cactus',['cactus_top','cactus_side','cactus_bottom'],(1,0,1,15,16,15),2,0,False),(82,'Clay','clay',None,2,0,False),(85,'Fence','planks_oak',(6,0,6,10,16,10),2,0,False),(87,'Netherrack','netherrack',None,2,0,False),(88,'Soul Sand','soul_sand',(0,0,0,16,14,16),2,0,False),(89,'Glowstone','glowstone',None,2,0,False),(96,'Trapdoor','trapdoor',(0,0,0,16,3,16),2,1,False),(98,'Stone Bricks','stonebrick',None,2,0,False),(101,'Iron Bars','iron_bars',(7,0,0,9,16,16),2,1,False),(102,'Glass Pane','glass',(7,0,0,9,16,16),2,1,False),(112,'Nether Bricks','nether_brick',None,2,0,False),(121,'End Stone','end_stone',None,2,0,False),(129,'Emerald Ore','emerald_ore',None,2,0,False),(133,'Emerald Block','emerald_block',None,2,0,False),(152,'Redstone Block','redstone_block',None,2,0,False),(155,'Quartz','quartz_block_side',None,2,0,False),(165,'Slime','slime',None,2,3,False),(169,'Sea Lantern','sea_lantern',None,2,0,False),(172,'Terracotta','hardened_clay',None,2,0,False),(174,'Packed Ice','ice_packed',None,3,0,False)]:
    if next_id>254:break
    add(mc,None,name,tex,box=box or (0,0,0,16,16,16),collision=collision,draw=draw,sprite=sprite,bright=int(mc in (50,89,169)))
# Preserve meaningful visuals for legacy fallback IDs in enhanced maps.
# These are renderer-only definitions, not Java state mappings.
classic_fallback={19:('Sponge','sponge'),21:('Red Cloth','wool_colored_red'),22:('Orange Cloth','wool_colored_orange'),23:('Yellow Cloth','wool_colored_yellow'),24:('Lime Cloth','wool_colored_lime'),25:('Green Cloth','wool_colored_green'),26:('Aqua Cloth','wool_colored_cyan'),27:('Cyan Cloth','wool_colored_cyan'),28:('Light Blue Cloth','wool_colored_light_blue'),29:('Blue Cloth','wool_colored_blue'),30:('Purple Cloth','wool_colored_purple'),31:('Magenta Cloth','wool_colored_magenta'),32:('Pink Cloth','wool_colored_pink'),33:('Light Pink Cloth','wool_colored_pink'),34:('Black Cloth','wool_colored_black'),35:('Gray Cloth','wool_colored_gray'),36:('White Cloth','wool_colored_white'),37:('Flower','flower_dandelion'),38:('Poppy','flower_rose'),39:('Brown Mushroom','mushroom_brown'),40:('Red Mushroom','mushroom_red'),41:('Gold','gold_block'),42:('Iron','iron_block'),43:('Double Slab','stone_slab'),44:('Slab','stone_slab'),45:('Brick','brick'),46:('TNT','tnt_side'),47:('Bookshelf','bookshelf'),48:('Mossy Cobblestone','cobblestone_mossy'),49:('Obsidian','obsidian')}
for cid,(name,tex) in classic_fallback.items():
    add(None,None,name,tex,cid=cid,sprite=37<=cid<=40,collision=0 if 37<=cid<=40 else 2,draw=1 if 37<=cid<=40 else 0,box=(0,0,0,16,8 if cid==44 else 16,16))
assert len(tiles)<=256,(len(tiles),next_id)
(R/'assets/catalog.json').write_text(json.dumps({'tiles':tiles,'blocks':defs},indent=2))
print(len(defs),'definitions',len(tiles),'textures',next_id)
