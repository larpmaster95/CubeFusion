'use strict';
// World columns remain keyed by signed Java chunk coordinates. The renderer has
// a bounded 12x12 column cache; rebasing preserves overlapping terrain in place.
const {packet}=require('./native-ui');
const SIZE=192, HEIGHT=256, COL=16*16*HEIGHT;
const key=(x,z)=>`${x},${z}`;
function origin(p){return {x:Math.floor(p.x/16)*16-SIZE/2,z:Math.floor(p.z/16)*16-SIZE/2};}
function contains(ox,oz,x,z){return x*16>=ox&&z*16>=oz&&x*16<ox+SIZE&&z*16<oz+SIZE;}
function setup(epoch,ox=0,oz=0){return packet(39,b=>{b.writeUInt32BE(epoch,1);b.writeInt32BE(ox,5);b.writeInt32BE(oz,9);});}
function rebase(dx,dz,epoch){return packet(43,b=>{b.writeInt32BE(dx,1);b.writeInt32BE(dz,5);b.writeUInt32BE(epoch,9);});}
// Atomic RLE column: begin, 1..15 runs per packet, commit. Empty columns also
// travel through this format, so unloads overwrite previously occupied slots.
function* column(cx,cz,data,width,epoch){
 if(data&&data.length!==COL*width)throw Error('Invalid mapped column');
 yield packet(40,b=>{b[1]=cx;b[2]=cz;b.writeUInt32BE(epoch,3);});
 let runs=[];const read=i=>data?(width===2?data.readUInt16LE(i*2):data[i]):0;
 for(let i=0;i<COL;){const v=read(i);let n=1;while(i+n<COL&&n<65535&&read(i+n)===v)n++;runs.push([v,n]);i+=n;if(runs.length===15){yield runPacket(runs);runs=[];}}
 if(runs.length)yield runPacket(runs);
 yield packet(42);
}
function runPacket(runs){return packet(41,b=>{b[1]=runs.length;for(let i=0;i<runs.length;i++){b.writeUInt16BE(runs[i][0],2+i*4);b.writeUInt16BE(runs[i][1],4+i*4);}});}
class ChunkStream{
 constructor(session){this.s=session;this.epoch=1;this.queue=new Set();}
 init(){this.queue.clear();this.epoch=1;this.s.send(setup(this.epoch,this.s.ox,this.s.oz));}
 mark(x,z){if(contains(this.s.ox,this.s.oz,x,z))this.queue.add(key(x,z));}
 shift(x,z){const s=this.s,ox=s.ox,oz=s.oz;const dx=x-ox,dz=z-oz;if(!dx&&!dz)return false;
 this.epoch=(this.epoch+1)>>>0||1;s.ox=x;s.oz=z;s.pendingPos=null;s.send(rebase(dx,dz,this.epoch));
 for(const k of this.queue){const [a,b]=k.split(',').map(Number);if(!contains(x,z,a,b))this.queue.delete(k);}
 for(let a=x/16;a<(x+SIZE)/16;a++)for(let b=z/16;b<(z+SIZE)/16;b++)if(!contains(ox,oz,a,b)&&s.world.chunks.has(key(a,b)))this.mark(a,b);
 return true;
 }
 refresh(){const s=this.s;for(let x=s.ox/16;x<(s.ox+SIZE)/16;x++)for(let z=s.oz/16;z<(s.oz+SIZE)/16;z++)this.mark(x,z);}
 flush(limit=192*1024,columns=4){const s=this.s;if(!s.pos||s.socket.writableLength>512*1024)return;const cx=Math.floor(s.pos.x/16),cz=Math.floor(s.pos.z/16);const pending=[...this.queue].map(k=>({k,coord:k.split(',').map(Number)})).sort((a,b)=>((a.coord[0]-cx)**2+(a.coord[1]-cz)**2)-((b.coord[0]-cx)**2+(b.coord[1]-cz)**2));let bytes=0,count=0;
 for(const {k,coord:[x,z]} of pending){if(count>=columns||bytes>=limit)break;this.queue.delete(k);if(!contains(s.ox,s.oz,x,z))continue;const data=s.world.chunks.get(k);const payload=Buffer.concat([...column(x-s.ox/16,z-s.oz/16,data,s.world.width,this.epoch)]);s.send(payload);bytes+=payload.length;count++;}
 if(count)s.send(packet(44));return count;
 }
}
module.exports={SIZE,HEIGHT,COL,origin,contains,column,ChunkStream,setup,rebase};
