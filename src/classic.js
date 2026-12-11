'use strict';
const zlib=require('node:zlib');
const fixed=s=>{const b=Buffer.alloc(64,32);Buffer.from(String(s).replace(/[^\x20-\x7e]/g,'?'),'ascii').copy(b,0,0,64);return b;};
const text=b=>b.toString('ascii').replace(/ +$/,'');
const byte=n=>((Math.round(n)%256)+256)%256;
const ang=n=>byte(n*256/360);
// Java yaw 0 faces +Z; Classic yaw 0 faces -Z.
const yawToClassic=n=>ang(n+180), yawToJava=n=>n*360/256-180;
const pitchToJava=n=>(n>127?n-256:n)*360/256;
const coord=n=>Math.max(-32768,Math.min(32767,Math.round(n*32)));
function identify(name,motd){return Buffer.concat([Buffer.from([0,7]),fixed(name),fixed(motd),Buffer.from([0])]);}
function msg(s){return Buffer.concat([Buffer.from([13,255]),fixed(s)]);}
function spawn(id,name,p){return Buffer.concat([Buffer.from([7,id]),fixed(name),teleport(id,p).subarray(2)]);}
function teleport(id,p){const b=Buffer.alloc(10);b[0]=8;b[1]=id;b.writeInt16BE(coord(p.x),2);b.writeInt16BE(coord(p.y+51/32),4);b.writeInt16BE(coord(p.z),6);b[8]=yawToClassic(p.yaw||0);b[9]=ang(p.pitch||0);return b;}
function block(x,y,z,t,wide=false){const b=Buffer.alloc(wide?9:8);b[0]=6;b.writeUInt16BE(x,1);b.writeUInt16BE(y,3);b.writeUInt16BE(z,5);if(wide)b.writeUInt16BE(t,7);else b[7]=t;return b;}
function mapPackets(blocks,w,h,d,wide=false){if(wide){const volume=w*h*d;const lo=Buffer.alloc(volume),hi=Buffer.alloc(volume);if(blocks.length!==volume&&blocks.length!==volume*2)throw Error("Invalid wide map");for(let i=0;i<volume;i++){lo[i]=blocks.length===volume?blocks[i]:blocks[i*2];if(blocks.length!==volume)hi[i]=blocks[i*2+1];}const low=mapPackets(lo,w,h,d),high=mapPackets(hi,w,h,d);for(const p of low.slice(1,-1))p[1027]=0;for(const p of high.slice(1,-1))p[1027]=1;return [low[0],...low.slice(1,-1),...high.slice(1,-1),low.at(-1)];}if(blocks.length!==w*h*d)throw Error('Invalid map size');const size=Buffer.alloc(4);size.writeUInt32BE(blocks.length);const data=zlib.gzipSync(Buffer.concat([size,blocks]),{level:3});const out=[Buffer.from([2])];for(let i=0;i<data.length;i+=1024){const b=Buffer.alloc(1028);b[0]=3;const n=Math.min(1024,data.length-i);b.writeUInt16BE(n,1);data.copy(b,3,i,i+n);b[1027]=Math.floor((i+n)*100/data.length);out.push(b);}const end=Buffer.alloc(7);end[0]=4;end.writeUInt16BE(w,1);end.writeUInt16BE(h,3);end.writeUInt16BE(d,5);out.push(end);return out;}
const sizes={0:131,5:9,8:10,13:66,16:67,17:69,19:2,53:66};
class Parser{constructor(onPacket){this.buf=Buffer.alloc(0);this.onPacket=onPacket;}feed(b){this.buf=Buffer.concat([this.buf,b]);if(this.buf.length>1024*1024)throw Error('Classic buffer limit');while(this.buf.length){const n=sizes[this.buf[0]]+(this.wide&&[5,8].includes(this.buf[0])?1:0);if(!n)throw Error('Unsupported Classic opcode '+this.buf[0]);if(this.buf.length<n)return;const p=this.buf.subarray(0,n);this.buf=this.buf.subarray(n);this.onPacket(p);}}}
function spawnSkin(id,name,skin,p){return Buffer.concat([Buffer.from([33,id]),fixed(name),fixed(skin||name),teleport(id,p).subarray(2)]);}
function model(id,name){return Buffer.concat([Buffer.from([29,id]),fixed(name)]);}
module.exports={spawnSkin,model,fixed,text,identify,msg,spawn,teleport,block,mapPackets,Parser,yawToJava,pitchToJava,yawToClassic};
