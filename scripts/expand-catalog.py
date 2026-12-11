import json,pathlib
p=pathlib.Path(__file__).resolve().parents[1]/'assets/catalog.json'; c=json.loads(p.read_text()); tiles=c['tiles']; blocks=c['blocks']; used={d['mc'] for d in blocks}; nextid=max(d['id'] for d in blocks)+1
# Explicit 1.8 block texture names. Some models use a representative texture; see README.
entries='''19 sponge
23 dispenser_front_horizontal
25 noteblock
27 rail_golden
28 rail_detector
29 piston_top_sticky
32 deadbush
33 piston_top_normal
34 piston_inner
36 piston_side
39 mushroom_brown
40 mushroom_red
43 stone_slab_top
51 fire_layer_0
52 mob_spawner
53 planks_oak
55 redstone_dust_line
59 wheat_stage_7
62 furnace_front_on
63 planks_oak
66 rail_normal
67 cobblestone
68 planks_oak
69 lever
70 stone
72 planks_oak
73 redstone_ore
74 redstone_ore
75 redstone_torch_off
76 redstone_torch_on
77 stone
83 reeds
84 jukebox_side
86 pumpkin_face_off
90 portal
91 pumpkin_face_on
92 cake_side
93 repeater_off
94 repeater_on
97 stonebrick
99 mushroom_block_skin_brown
100 mushroom_block_skin_red
103 melon_side
104 pumpkin_stem_connected
105 melon_stem_connected
106 vine
107 planks_oak
108 brick
109 stonebrick
110 mycelium_top
111 waterlily
113 nether_brick
114 nether_brick
115 nether_wart_stage_2
116 enchanting_table_top
117 brewing_stand
118 cauldron_side
119 end_portal_frame_top
120 end_portal_frame_top
122 dragon_egg
123 redstone_lamp_off
124 redstone_lamp_on
125 planks_oak
127 cocoa_stage_2
128 sandstone_normal
130 obsidian
131 trip_wire_source
132 trip_wire
134 planks_spruce
135 planks_birch
136 planks_jungle
137 command_block
138 beacon
139 cobblestone
140 flower_pot
141 carrots_stage_3
142 potatoes_stage_3
143 planks_oak
144 stone
145 anvil_base
146 chest_side
147 gold_block
148 iron_block
149 comparator_off
150 comparator_on
151 daylight_detector_top
153 quartz_ore
154 hopper_outside
156 quartz_block_side
157 rail_activator
158 dropper_front_horizontal
160 glass_white
161 leaves_acacia
163 planks_acacia
164 planks_big_oak
166 barrier
167 iron_trapdoor
168 prismarine_rough
170 hay_block_side
171 wool_colored_white
173 coal_block
175 double_plant_grass_bottom
176 planks_oak
177 planks_oak
178 daylight_detector_inverted_top
179 red_sandstone_normal
180 red_sandstone_normal
181 red_sandstone_top
182 red_sandstone_top
183 planks_spruce
184 planks_birch
185 planks_jungle
186 planks_big_oak
187 planks_acacia
188 planks_spruce
189 planks_birch
190 planks_jungle
191 planks_big_oak
192 planks_acacia
193 door_spruce_lower
194 door_birch_lower
195 door_jungle_lower
196 door_acacia_lower
197 door_dark_oak_lower'''
labels={23:'Dispenser',25:'Note Block',27:'Powered Rail',28:'Detector Rail',29:'Sticky Piston',34:'Piston Head',36:'Moving Piston',43:'Double Slab',52:'Monster Spawner',53:'Oak Stairs',55:'Redstone Wire',59:'Wheat',63:'Standing Sign',67:'Cobblestone Stairs',68:'Wall Sign',70:'Stone Pressure Plate',72:'Wood Pressure Plate',77:'Stone Button',83:'Sugar Cane',86:'Pumpkin',91:'Jack o Lantern',97:'Infested Stone',104:'Pumpkin Stem',105:'Melon Stem',107:'Oak Fence Gate',108:'Brick Stairs',109:'Stone Brick Stairs',110:'Mycelium',111:'Lily Pad',113:'Nether Brick Fence',114:'Nether Brick Stairs',115:'Nether Wart',116:'Enchanting Table',117:'Brewing Stand',118:'Cauldron',119:'End Portal',120:'End Portal Frame',122:'Dragon Egg',123:'Redstone Lamp',124:'Lit Redstone Lamp',125:'Double Wood Slab',128:'Sandstone Stairs',130:'Ender Chest',131:'Tripwire Hook',132:'Tripwire',134:'Spruce Stairs',135:'Birch Stairs',136:'Jungle Stairs',139:'Cobblestone Wall',144:'Skull',146:'Trapped Chest',147:'Light Pressure Plate',148:'Heavy Pressure Plate',153:'Nether Quartz Ore',154:'Hopper',156:'Quartz Stairs',157:'Activator Rail',158:'Dropper',160:'Stained Glass Pane',163:'Acacia Stairs',164:'Dark Oak Stairs',170:'Hay Bale',171:'Carpet',175:'Double Plant',176:'Standing Banner',177:'Wall Banner',180:'Red Sandstone Stairs',181:'Double Red Sandstone Slab',182:'Red Sandstone Slab'}
sprites={32,39,40,51,59,75,76,83,104,105,106,115,141,142,175}; thin={27,28,55,66,70,72,93,94,111,132,147,148,149,150,157,171}; doors={193,194,195,196,197}; stairs={53,67,108,109,114,128,134,135,136,156,163,164,180}; non={36,51,55,63,68,69,77,90,119,131,132,143,144,166,176,177};
def add(mc,tex,meta=None,name=None,box=None,collision=None,draw=None,sprite=None,bright=None):
 global nextid
 if nextid>=768:raise RuntimeError('Block limit')
 if isinstance(tex,str):tex=[tex]*6
 for t in tex:
  if t not in tiles:tiles.append(t)
 sp=mc in sprites if sprite is None else sprite
 if box is None:box=[0,0,0,16,1 if mc in thin else 8 if mc in stairs or mc==182 else 16,16]
 if collision is None:collision=0 if sp or mc in non or mc in {27,28,55,66,93,94,132,149,150,157} else 2
 if draw is None:draw=4 if mc==166 else 1 if sp or mc in non or mc in thin or mc in doors else 0
 blocks.append(dict(id=nextid,mc=mc,meta=meta,name=name or labels.get(mc,tex[0].replace('_',' ').title()),textures=[tiles.index(t) for t in tex],box=box,collision=collision,draw=draw,sprite=sp,bright=int(mc in {51,62,74,76,91,124,138}) if bright is None else bright));nextid+=1
for line in entries.splitlines():
 mc,tex=line.split();mc=int(mc)
 if mc not in used:add(mc,tex,box=[0,0,0,16,16,3] if mc in doors else None)
# Add selected variants with distinct textures and geometry.
colors=['white','orange','magenta','light_blue','yellow','lime','pink','gray','silver','cyan','purple','blue','brown','green','red','black']
for i,col in enumerate(colors):
 add(171,'wool_colored_'+col,[i],col+' Carpet',box=[0,0,0,16,1,16],draw=0)
 add(160,'glass_'+col,[i],col+' Glass Pane',box=[7,0,0,9,16,16],draw=3)
for mc,ts in [(1,['stone','stone_granite','stone_granite_smooth','stone_diorite','stone_diorite_smooth','stone_andesite','stone_andesite_smooth']),(3,['dirt','coarse_dirt','podzol_top']),(12,['sand','red_sand']),(19,['sponge','sponge_wet']),(98,['stonebrick','stonebrick_mossy','stonebrick_cracked','stonebrick_carved']),(168,['prismarine_rough','prismarine_bricks','prismarine_dark']),(179,['red_sandstone_normal','red_sandstone_carved','red_sandstone_smooth'])]:
 for i,t in enumerate(ts):
  if i:add(mc,t,[i],t.replace('_',' ').title())
for mc,base,n in [(59,'wheat_stage_',8),(141,'carrots_stage_',4),(142,'potatoes_stage_',4),(115,'nether_wart_stage_',3)]:
 for i in range(8 if mc!=115 else 4):add(mc,base+str(min(n-1,i if mc in (59,115) else i//2)),[i],labels.get(mc,base)+f' {i}',sprite=True)
for mc in doors:
 for m in range(16):
  base=dict((int(a),b) for a,b in (x.split() for x in entries.splitlines()))[mc];t=base.replace('lower','upper') if m&8 else base;f=(m&3)+(1 if m&4 else 0);f%=4;box=[[0,0,0,16,16,3],[13,0,0,16,16,16],[0,0,13,16,16,16],[0,0,0,3,16,16]][f];add(mc,t,[m],t.replace('_',' ').title(),box=box,draw=1)
assert all(i in {d['mc'] for d in blocks} for i in range(1,198));assert len(tiles)<=512
p.write_text(json.dumps(c,indent=2)+'\n');print(len(blocks),len(tiles),nextid)
