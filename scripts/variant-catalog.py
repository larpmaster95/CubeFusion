"""Append metadata-specific model slots without moving any legacy IDs."""
import json,pathlib,copy,sys
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from modelbake import state
p=root/'assets/catalog.json';c=json.loads(p.read_text());blocks=c['blocks'];nextid=max(b['id'] for b in blocks)+1
for mc in range(1,198):
 if not state(mc,0) or all(state(mc,m)==state(mc,0) for m in range(16)):continue
 defs=[b for b in blocks if b['mc']==mc]
 if not defs:continue
 for m in range(16):
  old=next((b for b in reversed(defs) if b['meta'] is not None and m in b['meta']),defs[0])
  if old['meta']==[m]:continue
  b=copy.deepcopy(old);b.update(id=nextid,meta=[m],name=f'{old["name"]} [{m}]')
  if mc in (77,143):
   b['box']=[5,6,14 if not m&8 else 15,11,10,16];b['draw']=1
  if mc in (70,72,147,148):b['box']=[1,0,1,15,1 if m else 2,15]
  if mc==92:b['box']=[1+min(m,6)*2,0,1,15,8,15]
  if mc==78:b['box']=[0,0,0,16,2*(1+(m&7)),16]
  nextid+=1;blocks.append(b)
assert nextid<=4096
p.write_text(json.dumps(c,separators=(',',':'))+'\n')
print(len(blocks),'definitions; highest ID',nextid-1)
