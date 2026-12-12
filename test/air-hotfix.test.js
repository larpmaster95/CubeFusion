'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),V=require('../src/visuals'),B=require('../src/blocks'),{World}=require('../src/world'),Ch=require('../src/chunks'),C=require('../src/classic'),zlib=require('node:zlib');
test('Expanded palette preserves air and legacy 768-ID clients',()=>{
 assert.equal(V.catalog.blocks.filter(d=>d.id<=767).length,767);
 const seen=new Set();for(const d of V.catalog.blocks){const p=V.definition(d,true,true),wire=p.readUInt16BE(1);assert.equal(wire,wire%4096);assert.notEqual(wire%4096,0);assert.ok(!seen.has(wire));seen.add(wire);}
 assert.equal(768%768,0); // exact failure in 0.8
 assert.throws(()=>V.definition({...V.catalog.blocks[0],id:4096},true,true));assert.throws(()=>V.definition({...V.catalog.blocks[0],id:0},true,true));assert.throws(()=>V.validateCatalog([{id:1,mc:1},{id:1,mc:2}]));
});
test('all states in each negotiated mapping are in range; all air metadata stays zero',()=>{
 for(const t of [B.table,V.table,V.wideTable,V.compactWide,V.fallbackWide,V.legacyWide]){const w=t.length===131072?2:1;for(let i=0;i<65536;i++){const id=w===2?t.readUInt16LE(i*2):t[i];assert.ok(id<=V.MAX_BLOCK_ID);if(i<16)assert.equal(id,0);}}
 for(let mc=1;mc<=197;mc++)for(let meta=0;meta<16;meta++){const id=V.wideTable.readUInt16LE((mc*16+meta)*2);assert.equal(V.byId.get(id).mc,mc);}
});
test('air, dark oak gates, dark oak slabs and barriers remain separate through snapshots, edits and streaming',()=>{
 const states=[0,166*16,186*16,186*16+4,187*16,126*16+5,126*16+13,0];const b=Buffer.alloc(8192);states.forEach((s,i)=>b.writeUInt16LE(s,i*2));const world=new World(V.wideTable);world.load(0,0,1,b);
 const ids=states.map(s=>V.wideTable.readUInt16LE(s*2));assert.equal(new Set(ids).size,7);assert.equal(ids[0],0);assert.equal(ids[1],50);assert.equal(world.get(0,0,0),0);assert.equal(world.get(7,0,0),0);assert.equal(world.get(1,0,0),50);assert.equal(V.byId.get(ids[2]).collision,2);assert.equal(V.byId.get(ids[3]).collision,0);
 const snapshot=world.snapshot(0,0,16);const packets=C.mapPackets(snapshot,16,256,16,true);for(const hi of [0,1]){const data=zlib.gunzipSync(Buffer.concat(packets.filter(p=>p[0]===3&&p[1027]===hi).map(p=>p.subarray(3,3+p.readUInt16BE(1)))));ids.forEach((id,i)=>assert.equal(data[i+4],hi?id>>8:id&255));}
 const stream=[...Ch.column(0,0,world.chunks.get('0,0'),2,1)];let decoded=[];for(const p of stream){if(p[2]!==41)continue;for(let i=0;i<p[3];i++){const id=p.readUInt16BE(4+i*4),n=p.readUInt16BE(6+i*4);assert.ok(id<=V.MAX_BLOCK_ID);for(let j=0;j<n;j++)decoded.push(id);}}assert.equal(decoded.length,65536);assert.deepEqual(decoded.slice(0,8),ids);
 world.set(2,0,0,0);assert.equal(world.get(2,0,0),0);assert.equal(world.state(2,0,0),0);
});
