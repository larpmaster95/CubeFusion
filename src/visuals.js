'use strict';
const C=require('./classic'), B=require('./blocks'), catalog=require('../assets/catalog.json');
// ClassiCube 1.4.0's EXTENDED_BLOCKS limit is 0x2FF (767). ID 0 is always air.
const MAX_BLOCK_ID=767;
function validateCatalog(blocks){const ids=new Set();for(const d of blocks){if(!Number.isInteger(d.id)||d.id<1||d.id>MAX_BLOCK_ID||ids.has(d.id))throw Error(`Invalid or duplicate renderer block ID: ${d.id}`);if(d.mc===0)throw Error('Air must not be redefined');ids.add(d.id);}}
validateCatalog(catalog.blocks);
const table=Buffer.from(B.table), wideTable=Buffer.alloc(131072), fallbackWide=Buffer.alloc(131072), compactWide=Buffer.alloc(131072), byId=new Map(catalog.blocks.map(d=>[d.id,d]));
for(let i=0;i<65536;i++)wideTable.writeUInt16LE(table[i],i*2);
// Apply broad mappings first, exact metadata variants second.
for(const d of [...catalog.blocks.filter(d=>d.meta===null),...catalog.blocks.filter(d=>d.meta!==null)])if(d.mc!==null)for(const m of d.meta||Array.from({length:16},(_,i)=>i)){wideTable.writeUInt16LE(d.id,(d.mc*16+m)*2);if(d.id<256&&d.textures.every(t=>t<256))table[d.mc*16+m]=d.id;}
// Invalid/reserved metadata values use a representative state of the SAME Java block.
for(let id=1;id<=197;id++){const first=catalog.blocks.find(d=>d.mc===id);if(!first)continue;for(let m=0;m<16;m++){const off=(id*16+m)*2;const d=byId.get(wideTable.readUInt16LE(off));if(d?.mc!==id)wideTable.writeUInt16LE(first.id,off);}}
for(let i=0;i<65536;i++){fallbackWide.writeUInt16LE(B.table[i],i*2);compactWide.writeUInt16LE(table[i],i*2);}
function definition(d,wide=false,wideTex=false){if(!Number.isInteger(d.id)||d.id<1||d.id>(wide?MAX_BLOCK_ID:255))throw Error(`Invalid block definition ID: ${d.id}`);const [top,left,right,front,back,bottom]=d.textures;const id=wide?Buffer.from([d.id>>8,d.id&255]):Buffer.from([d.id]);const tex=[top,...(d.sprite?[left]:[left,right,front,back]),bottom];const t=Buffer.from(wideTex?tex.flatMap(v=>[v>>8,v&255]):tex);const tail=[d.collision===0||d.draw!==0||d.collision===5?1:0,d.collision===2?4:0,d.bright];return Buffer.concat([Buffer.from([d.sprite?0x23:0x25]),id,C.fixed(d.name),Buffer.from([d.collision,d.speed||128]),t,Buffer.from([...tail,...(d.sprite?[0]:d.box),d.draw,0,255,255,255])]);}
const extensions={CustomBlocks:1,BlockDefinitions:1,BlockDefinitionsExt:2,EnvMapAspect:1,EnvColors:1,HeldBlock:1,SetHotbar:1,InventoryOrder:1,HackControl:1,MessageTypes:1,PluginMessages:1,CubeFusionInventory:1,CubeFusionChunks:1,CubeFusionDecorations:1,ExtendedBlocks:1,ExtendedTextures:1,ExtPlayerList:2,ChangeModel:1};
function extInfo(n){const b=Buffer.alloc(67);b[0]=0x10;C.fixed('CubeFusion 0.8.1').copy(b,1);b.writeUInt16BE(n,65);return b;}
function extEntry(n,v){const b=Buffer.alloc(69);b[0]=0x11;C.fixed(n).copy(b,1);b.writeInt32BE(v,65);return b;}
function color(n,r,g,b){const p=Buffer.alloc(8);p[0]=25;p[1]=n;[r,g,b].forEach((x,i)=>p.writeInt16BE(x,2+2*i));return p;}
function envUrl(url){if(url.length>64)throw Error('Pack URL too long');return Buffer.concat([Buffer.from([40]),C.fixed(url)]);}
function hacks(fly){const b=Buffer.from([32,+fly,0,0,0,1,0,0]);b.writeInt16BE(-1,6);return b;}
function blockForItem(item,enhanced,wide=false){if(!item||item.blockId<=0)return 0;const id=item.blockId,damage=item.itemDamage||0;if(id>197)return 0;const state=(id<<4)|(damage&15);return enhanced&&wide?wideTable.readUInt16LE(state*2):(enhanced?table:B.table)[state];}
module.exports={MAX_BLOCK_ID,validateCatalog,table,wideTable,fallbackWide,compactWide,byId,catalog,definition,extensions,extInfo,extEntry,color,envUrl,hacks,blockForItem};
