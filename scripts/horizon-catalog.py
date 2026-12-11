"""Add metadata variants to the existing protocol-47 catalog. No game assets bundled."""
import json,pathlib,copy
p=pathlib.Path(__file__).resolve().parents[1]/'assets/catalog.json';c=json.loads(p.read_text());bs=c['blocks'];ts=c['tiles'];n=max(b['id'] for b in bs)+1
if any(b.get('model')=='stairs' for b in bs):raise SystemExit('Horizon variants already present')
def add(mc,meta,name,tex=None,**kw):
 global n
 if n>=768:raise ValueError('Block palette exhausted')
 b=copy.deepcopy(next(b for b in bs if b['mc']==mc));b.update(id=n,meta=meta,name=name,**kw)
 if tex:
  tex=[tex]*6 if isinstance(tex,str) else tex
  for t in tex:
   if t not in ts:ts.append(t)
  b['textures']=[ts.index(t) for t in tex]
 bs.append(b);n+=1
woods=['oak','spruce','birch','jungle','acacia','big_oak']
for mc,ws in [(6,woods),(18,woods[:4]),(161,woods[4:])]:
 for i,w in enumerate(ws):add(mc,[j for j in range(16) if j%(8 if mc==6 else 4 if mc==18 else 2)==i],w.replace('_',' ').title()+(' Sapling' if mc==6 else ' Leaves'),('sapling_' if mc==6 else 'leaves_')+w)
for i,t in enumerate(['deadbush','tallgrass','fern']):add(31,[i],t.title(),t)
for i,t in enumerate(['poppy','blue_orchid','allium','houstonia','tulip_red','tulip_orange','tulip_white','tulip_pink','oxeye_daisy']):add(38,[i],t.title(),'flower_'+('rose' if i==0 else t))
for i,t in enumerate(['sandstone_normal','sandstone_carved','sandstone_smooth']):add(24,[i],t.title(),['sandstone_top',t,t,t,t,'sandstone_bottom'])
for i,w in enumerate(woods):add(125,[i,i+8],w.title()+' Double Slab','planks_'+w)
for mc,t in [(53,'planks_oak'),(67,'cobblestone'),(108,'brick'),(109,'stonebrick'),(114,'nether_brick'),(128,'sandstone_normal'),(134,'planks_spruce'),(135,'planks_birch'),(136,'planks_jungle'),(156,'quartz_block_side'),(163,'planks_acacia'),(164,'planks_big_oak'),(180,'red_sandstone_normal')]:
 for m in range(8):add(mc,[m,m+8],next(b['name'] for b in bs if b['mc']==mc)+f' {m}',t,model='stairs',modelMeta=m,box=[0,0,0,16,16,16],draw=1)
for mc,t in [(27,'rail_golden'),(28,'rail_detector'),(157,'rail_activator')]:
 add(mc,list(range(8,16)),t.title()+' Powered',t+'_powered')
add(66,[6,7,8,9],'Curved Rail','rail_normal_turned')
for i,t in enumerate(['quartz_block_side','quartz_block_chiseled','quartz_block_lines','quartz_block_lines','quartz_block_lines']):
 top='quartz_block_lines_top' if i>=2 else 'quartz_block_chiseled_top' if i==1 else 'quartz_block_top';tex=[top,t,t,t,t,top]
 if i==3:tex=[t,top,top,t,t,t]
 if i==4:tex=[t,t,t,top,top,t]
 add(155,[i],'Quartz '+str(i),tex)
for i,t in enumerate(['stone','sandstone_normal','planks_oak','cobblestone','brick','stonebrick','nether_brick','quartz_block_side']):add(43,[i,i+8],'Double Slab '+str(i),t)
for mc,side,front,top in [(61,'furnace_side','furnace_front_off','furnace_top'),(62,'furnace_side','furnace_front_on','furnace_top'),(23,'furnace_side','dispenser_front_horizontal','furnace_top'),(158,'furnace_side','dropper_front_horizontal','furnace_top')]:
 for m,face in [(2,3),(3,4),(4,1),(5,2)]:
  tex=[top,side,side,side,side,top];tex[face]=front;add(mc,[m,m+8],next(b['name'] for b in bs if b['mc']==mc)+' '+str(m),tex)
for i in range(3):add(127,[i*4+j for j in range(4)],'Cocoa '+str(i),'cocoa_stage_'+str(i),box=[4,4,4,12,12,12],draw=1)
for m,t in enumerate(['sunflower','syringa','grass','fern','rose','paeonia']):add(175,[m],'Double '+t,'double_plant_'+t+'_bottom')
for mc in [96,167]:
 for m in range(16):
  box=[0,13 if m&8 else 0,0,16,16 if m&8 else 3,16] if not m&4 else [[0,0,13,16,16,16],[0,0,0,16,16,3],[13,0,0,16,16,16],[0,0,0,3,16,16]][m&3]
  add(mc,[m],('Iron' if mc==167 else 'Wood')+' Trapdoor '+str(m),box=box,draw=1)
# Native fence families use the same connected geometry, with their own texture.
for b in bs:
 if b['mc'] in [85,113,188,189,190,191,192]:b['model']='fence';b['box']=[6,0,6,10,16,10];b['draw']=1
 if b['mc'] in [101,102,160]:b['model']='pane';b['box']=[7,0,0,9,16,16]
 if b['mc']==166:b['collision']=2 # barrier is invisible but solid
assert len(ts)<=512;assert n<=768
p.write_text(json.dumps(c,indent=2)+'\n');print(len(bs),len(ts),n)
