'use strict';
const {decodeSection,mapState}=require('./blocks');
const mod=(n,m)=>((n%m)+m)%m;
const key=(x,z)=>`${x},${z}`;
const pop=n=>{let c=0;for(;n;n&=n-1)c++;return c;};
class World{
 constructor(){this.chunks=new Map();}
 clear(){this.chunks.clear();}
 load(x,z,mask,data,full=true){const k=key(x,z);if(full&&!mask&&data.length===0){this.chunks.delete(k);return;}const count=pop(mask);if(data.length<count*8192)throw Error('Truncated chunk states');const col=full?Buffer.alloc(65536):Buffer.from(this.chunks.get(k)||Buffer.alloc(65536));let offset=0;for(let sy=0;sy<16;sy++)if(mask&(1<<sy)){decodeSection(data.subarray(offset,offset+8192)).copy(col,sy*4096);offset+=8192;}this.chunks.delete(k);this.chunks.set(k,col);while(this.chunks.size>1024)this.chunks.delete(this.chunks.keys().next().value);}
 bulk(meta,data,sky){let o=0;for(const c of meta){const n=pop(c.bitMap)*(8192+2048+(sky?2048:0))+256;if(o+n>data.length)throw Error('Truncated bulk chunk');this.load(c.x,c.z,c.bitMap,data.subarray(o,o+n));o+=n;}if(o!==data.length)throw Error('Unexpected bulk chunk length');}
 has(x,z){return this.chunks.has(key(Math.floor(x/16),Math.floor(z/16)));}
 get(x,y,z){if(y<0||y>=256)return 0;const c=this.chunks.get(key(Math.floor(x/16),Math.floor(z/16)));return c?c[(y*16+mod(z,16))*16+mod(x,16)]:0;}
 set(x,y,z,state){if(y<0||y>=256)return;const c=this.chunks.get(key(Math.floor(x/16),Math.floor(z/16)));if(c)c[(y*16+mod(z,16))*16+mod(x,16)]=mapState(state);}
 snapshot(ox,oz,w,h=256){const b=Buffer.alloc(w*w*h);for(let z=0;z<w;z+=16)for(let x=0;x<w;x+=16){const c=this.chunks.get(key((ox+x)/16,(oz+z)/16));if(!c)continue;for(let y=0;y<h;y++)for(let dz=0;dz<16;dz++){const from=(y*16+dz)*16;c.copy(b,(y*w+z+dz)*w+x,from,from+16);}}return b;}
}
module.exports={World,pop};
