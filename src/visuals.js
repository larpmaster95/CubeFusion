'use strict';
const C=require('./classic'), B=require('./blocks'), catalog=require('../assets/catalog.json');
const table=Buffer.from(B.table), byId=new Map(catalog.blocks.map(d=>[d.id,d]));
// Apply broad mappings first, exact metadata variants second.
for(const d of [...catalog.blocks.filter(d=>d.meta===null),...catalog.blocks.filter(d=>d.meta!==null)])if(d.mc!==null)for(const m of d.meta||Array.from({length:16},(_,i)=>i))table[d.mc*16+m]=d.id;
function definition(d){const [top,left,right,front,back,bottom]=d.textures;const prefix=[d.sprite?0x23:0x25,d.id];const tail=[d.collision===0||d.draw!==0||d.collision===5?1:0, d.collision===2?4:0,d.bright];return Buffer.concat([Buffer.from(prefix),C.fixed(d.name),Buffer.from([d.collision,128,top,...(d.sprite?[left]:[left,right,front,back]),bottom,...tail,...(d.sprite?[0]:d.box),d.draw,0,255,255,255])]);}
const extensions={CustomBlocks:1,BlockDefinitions:1,BlockDefinitionsExt:2,EnvMapAspect:1,EnvColors:1,HeldBlock:1,SetHotbar:1,InventoryOrder:1,HackControl:1,MessageTypes:1,PluginMessages:1,CubeFusionInventory:1};
function extInfo(n){const b=Buffer.alloc(67);b[0]=0x10;C.fixed('CubeFusion 0.4').copy(b,1);b.writeUInt16BE(n,65);return b;}
function extEntry(n,v){const b=Buffer.alloc(69);b[0]=0x11;C.fixed(n).copy(b,1);b.writeInt32BE(v,65);return b;}
function color(n,r,g,b){const p=Buffer.alloc(8);p[0]=25;p[1]=n;[r,g,b].forEach((x,i)=>p.writeInt16BE(x,2+2*i));return p;}
function envUrl(url){if(url.length>64)throw Error('Pack URL too long');return Buffer.concat([Buffer.from([40]),C.fixed(url)]);}
function hacks(fly){const b=Buffer.from([32,+fly,0,0,0,1,0,0]);b.writeInt16BE(40,6);return b;}
function blockForItem(item,enhanced){if(!item||item.blockId<=0)return 0;const id=item.blockId,damage=item.itemDamage||0;if(id>197)return 0;return (enhanced?table:B.table)[(id<<4)|(damage&15)];}
module.exports={table,byId,catalog,definition,extensions,extInfo,extEntry,color,envUrl,hacks,blockForItem};
