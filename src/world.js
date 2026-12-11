'use strict';
const {decodeSection,table}=require('./blocks');
const mod=(n,m)=>((n%m)+m)%m;
const key=(x,z)=>`${x},${z}`;
const pop=n=>{let c=0;for(;n;n&=n-1)c++;return c;};
class World{
 constructor(mapping=table){this.chunks=new Map();this.mapping=mapping;this.raw=new Map();}
 get width(){return this.mapping.length===131072?2:1;}
 mapped(state){return this.width===2?this.mapping.readUInt16LE((state&65535)*2):this.mapping[state&65535];}
 clear(){this.chunks.clear();this.raw.clear();}
 load(x,z,mask,data,full=true){const k=key(x,z);if(full&&!mask&&data.length===0){this.chunks.delete(k);this.raw.delete(k);return;}const count=pop(mask);if(data.length<count*8192)throw Error('Truncated chunk states');const col=full?Buffer.alloc(65536*this.width):Buffer.from(this.chunks.get(k)||Buffer.alloc(65536*this.width));const raw=full?Buffer.alloc(131072):Buffer.from(this.raw.get(k)||Buffer.alloc(131072));let offset=0;for(let sy=0;sy<16;sy++)if(mask&(1<<sy)){decodeSection(data.subarray(offset,offset+8192),this.mapping).copy(col,sy*4096*this.width);data.copy(raw,sy*8192,offset,offset+8192);offset+=8192;}this.chunks.delete(k);this.chunks.set(k,col);this.raw.set(k,raw);while(this.chunks.size>1024){const old=this.chunks.keys().next().value;this.chunks.delete(old);this.raw.delete(old);}}
 bulk(meta,data,sky){let o=0;for(const c of meta){const n=pop(c.bitMap)*(8192+2048+(sky?2048:0))+256;if(o+n>data.length)throw Error('Truncated bulk chunk');this.load(c.x,c.z,c.bitMap,data.subarray(o,o+n));o+=n;}if(o!==data.length)throw Error('Unexpected bulk chunk length');}
 has(x,z){return this.chunks.has(key(Math.floor(x/16),Math.floor(z/16)));}
 get(x,y,z){if(y<0||y>=256)return 0;const c=this.chunks.get(key(Math.floor(x/16),Math.floor(z/16)));const i=(y*16+mod(z,16))*16+mod(x,16);return c?(this.width===2?c.readUInt16LE(i*2):c[i]):0;}
 set(x,y,z,state){if(y<0||y>=256)return;const c=this.chunks.get(key(Math.floor(x/16),Math.floor(z/16)));if(c){const i=(y*16+mod(z,16))*16+mod(x,16);if(this.width===2)c.writeUInt16LE(this.mapped(state),i*2);else c[i]=this.mapped(state);this.raw.get(key(Math.floor(x/16),Math.floor(z/16))).writeUInt16LE(state&65535,i*2);}}
 state(x,y,z){if(y<0||y>=256)return 0;const c=this.raw.get(key(Math.floor(x/16),Math.floor(z/16)));return c?c.readUInt16LE(((y*16+mod(z,16))*16+mod(x,16))*2):0;}
 snapshot(ox,oz,w,h=256){const b=Buffer.alloc(w*w*h*this.width);for(let z=0;z<w;z+=16)for(let x=0;x<w;x+=16){const c=this.chunks.get(key((ox+x)/16,(oz+z)/16));if(!c)continue;for(let y=0;y<h;y++)for(let dz=0;dz<16;dz++){const from=(y*16+dz)*16;c.copy(b,((y*w+z+dz)*w+x)*this.width,from*this.width,(from+16)*this.width);}}return b;}
}
module.exports={World,pop};
