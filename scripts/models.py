"""Generate stable mesh identifiers from the CubeFusion block catalog."""
import json,pathlib
root=pathlib.Path(__file__).resolve().parents[1]
c=json.loads((root/'assets/catalog.json').read_text())['blocks']
assert len({b['id'] for b in c})==len(c), 'Duplicate palette ID'
assert all(1<=b['id']<=4095 and b['mc']!=0 for b in c), 'Invalid palette ID (0 is reserved for air; max 4095)'
keys={'BED_FOOT':'Bed Foot','BED_HEAD':'Bed Head','FENCE':'Fence','BARS':'Iron Bars','PANE':'Glass Pane','OAK_UPPER':'Oak Door Upper','IRON_UPPER':'Iron Door Upper'}
lines=['/* Generated from assets/catalog.json by scripts/models.py. */','#ifndef FUSION_MODELS_H','#define FUSION_MODELS_H']
for k,v in keys.items():
    matches=[b['id'] for b in c if b['name']==v]
    assert len(matches)==1,(k,matches)
    lines.append(f'#define FUSION_{k} {matches[0]}')
for material in ('Oak','Iron'):
    ids=[b['id'] for b in c if b['name'] in (material+' Door Lower',material+' Door Open')]
    lines.extend([f'#define FUSION_{material.upper()}_LOW_MIN {min(ids)}',f'#define FUSION_{material.upper()}_LOW_MAX {max(ids)}'])
lines.append('static const unsigned char Fusion_ModelKind[BLOCK_COUNT] = {')
for b in c:
    if b.get('model') in ('stairs','fence','pane'):lines.append(f' [{b["id"]}] = { {"stairs":1,"fence":2,"pane":3}[b["model"]]},')
lines.append('};')
lines.append('static const unsigned char Fusion_ModelMeta[BLOCK_COUNT] = {')
for b in c:
    if b.get('model')=='stairs':lines.append(f' [{b["id"]}] = {b["modelMeta"]},')
lines.append('};')
lines.append('static const unsigned char Fusion_JavaBlock[BLOCK_COUNT] = {')
for b in c:
    if b['mc'] is not None:lines.append(f' [{b["id"]}] = {b["mc"]},')
lines.extend(['};','#endif'])
(root/'client/src/FusionModels.h').write_text('\n'.join(lines)+'\n')
