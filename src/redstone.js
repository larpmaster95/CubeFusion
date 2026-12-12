'use strict';
// Original bounded local simulation. Java servers remain authoritative.
const DIR=[[1,0,0],[-1,0,0],[0,0,1],[0,0,-1],[0,1,0],[0,-1,0]], H=DIR.slice(0,4), F=[[0,0,1],[-1,0,0],[0,0,-1],[1,0,0]];
const TRACK=new Set([29,33,55,69,70,72,75,76,77,93,94,123,124,143,147,148,149,150,151,152,178,64,71,96,107,167,183,184,185,186,187,193,194,195,196,197]);
const id=s=>s>>>4, meta=s=>s&15,key=p=>p.join(','), add=(p,d)=>p.map((v,i)=>v+d[i]);
function source(s){let i=id(s),m=meta(s);if(i===152||i===76)return 15;if([69,77,143].includes(i))return m&8?15:0;if([70,72].includes(i))return m&1?15:0;if([147,148].includes(i))return m;if(i===94||i===150)return 15;if(i===151||i===178)return m;return 0;}
class Redstone {
 constructor(w){this.w=w;this.cells=new Map();this.timers=new Map();this.doorPower=new Map();this.comparator=new Map();this.rebuild();}
 rebuild(){for(const [chunk,values] of Object.entries(this.w.edits||{})){const [cx,cz]=chunk.split(',').map(Number);for(const [idx,s] of Object.entries(values)){const i=Number(idx);if(TRACK.has(id(s)))this.changed(cx*16+(i&15),i>>>8,cz*16+((i>>>4)&15),s);}}}
 changed(x,y,z,s){const p=[x,y,z],k=key(p);if(TRACK.has(id(s)))this.cells.set(k,p);else{this.cells.delete(k);this.timers.delete(k);this.doorPower.delete(k);this.comparator.delete(k);}}
 state(p){return this.w.state(...p);}
 interact(p,s){const i=id(s),m=meta(s),k=key(p);if(i===69){this.w.set(...p,s^8);return true;}if(i===77||i===143){this.w.set(...p,s|8);this.timers.set(k,{at:this.w.time+(i===77?20:30),state:i*16+(m&7)});return true;}if(i===93||i===94){this.w.set(...p,i*16+((m+4)&15));this.timers.delete(k);return true;}return false;}
 extend(p,s,d){const w=this.w,blocks=[],forbidden=new Set([7,8,9,10,11,23,29,33,34,36,49,54,55,61,62,63,64,68,71,84,90,119,120,130,137,138,144,146,154,158,166,176,177,193,194,195,196,197]);let q=add(p,d);while(id(this.state(q))){const v=this.state(q);if(blocks.length===12||q[1]<0||q[1]>255||forbidden.has(id(v)))return false;blocks.push({p:q,v});q=add(q,d);}if(q[1]<0||q[1]>255)return false;for(let i=blocks.length-1;i>=0;i--)w.set(...add(blocks[i].p,d),blocks[i].v);w.set(...add(p,d),34*16+(meta(s)&7)+(id(s)===29?8:0));w.set(...p,s|8);return true;}
 retract(p,s,d){const w=this.w,front=add(p,d);if(id(this.state(front))===34){w.set(...front,0);if(id(s)===29){const q=add(front,d),v=this.state(q),i=id(v);if([1,2,3,4,5,12,13,17,20,24,35,41,42,45,57,80,82,87,89,98,103,112,121,133,152,155,159,165,168,170,172,173,174,179].includes(i)){w.set(...front,v);w.set(...q,0);}}}w.set(...p,s&~8);}
 tick(){// Bounded to nearby circuits. Each wire starts unpowered, preventing self-latching loops.
  const w=this.w,near=p=>Math.abs(p[0]-w.pos.x)<=64&&Math.abs(p[2]-w.pos.z)<=64;const cells=[...this.cells.values()].filter(near).slice(0,4096), wires=new Map(), queue=[];
  for(const p of cells){let s=this.state(p),i=id(s),m=meta(s);if([70,72,147,148].includes(i)){const standing=Math.floor(w.pos.x)===p[0]&&Math.floor(w.pos.z)===p[2]&&w.pos.y>=p[1]&&w.pos.y<=p[1]+.8;const n=standing?1:0;if(n!==m)w.set(...p,i*16+n);}const k=key(p),timer=this.timers.get(k);if(timer&&w.time>=timer.at){this.timers.delete(k);if(id(s)===id(timer.state)||[93,94].includes(i)&&[93,94].includes(id(timer.state))||[75,76].includes(i)&&[75,76].includes(id(timer.state)))w.set(...p,timer.state);}}
  const emits=(s,from,to)=>{if([94,150].includes(id(s))){const d=F[meta(s)&3];if(!d.every((v,i)=>from[i]+v===to[i]))return 0;}return id(s)===150?(this.comparator.get(key(from))??15):source(s);};
  for(const p of cells)if(id(this.state(p))===55){let n=0;for(const d of DIR){const q=add(p,d);n=Math.max(n,emits(this.state(q),q,p));}wires.set(key(p),{p,n});if(n)queue.push(key(p));}
  for(let h=0;h<queue.length&&h<65536;h++){const a=wires.get(queue[h]);if(a.n<2)continue;for(const d of H){const b=wires.get(key(add(a.p,d)));if(b&&b.n<a.n-1){b.n=a.n-1;queue.push(key(b.p));}}}
  for(const {p,n} of wires.values())if(meta(this.state(p))!==n)w.set(...p,55*16+n);
  const power=(p,q)=>{const s=this.state(q);return id(s)===55?(wires.get(key(q))?.n||0):emits(s,q,p);};
  for(const p of cells){const s=this.state(p),i=id(s),m=meta(s),k=key(p);let n=0;for(const d of DIR)n=Math.max(n,power(p,add(p,d)));
   if(i===151||i===178){const daylight=Math.max(0,Math.min(15,Math.round(15*Math.cos((w.time%24000-6000)*Math.PI/12000))));const next=i*16+(i===151?daylight:15-daylight);if(s!==next)w.set(...p,next);}
   else if(i===75||i===76){const support=add(p,({1:[-1,0,0],2:[1,0,0],3:[0,0,-1],4:[0,0,1]})[m]||[0,-1,0]);let input=0;for(const d of DIR){const q=add(support,d);if(key(q)!==k)input=Math.max(input,power(support,q));}const desired=(input?75:76)*16+m;if(desired!==s){const old=this.timers.get(k);if(!old||old.state!==desired)this.timers.set(k,{state:desired,at:w.time+2});}else this.timers.delete(k);}
   else if(i===29||i===33){const facing=([[0,-1,0],[0,1,0],[0,0,-1],[0,0,1],[-1,0,0],[1,0,0]])[m&7];if(!facing)continue;const front=add(p,facing);let input=0;for(const d of DIR){const q=add(p,d);if(key(q)!==key(front))input=Math.max(input,power(p,q));}if(input&&!(m&8))this.extend(p,s,facing);else if(!input&&m&8)this.retract(p,s,facing);}
   else if(i===149||i===150){const d=F[m&3],input=power(p,add(p,d.map(v=>-v))),side=Math.max(power(p,add(p,[d[2],0,-d[0]])),power(p,add(p,[-d[2],0,d[0]])));const rear=add(p,d.map(v=>-v)),container=w.containers?.[key(rear)];let level=input;if(container?.slots?.length){const R=require('./survival-rules');const ratio=container.slots.reduce((a,v)=>a+R.count(v)/Math.max(1,R.stackLimit(v)),0)/container.slots.length;if(ratio>0)level=Math.max(level,Math.floor(ratio*14)+1);}const output=m&4?Math.max(0,level-side):level>=side?level:0;this.comparator.set(k,output);const next=(output?150:149)*16+((m&7)|(output?8:0));if(next!==s)w.set(...p,next);}
   else if(i===123||i===124){const next=(n?124:123)*16;if(next!==s)w.set(...p,next);}
   else if(i===93||i===94){const d=F[m&3],input=power(p,add(p,d.map(v=>-v))),desired=(input?94:93)*16+m;if(desired!==s){const old=this.timers.get(k);if(!old||old.state!==desired)this.timers.set(k,{state:desired,at:w.time+2*(1+(m>>2))});}else this.timers.delete(k);}
   else if([64,71,96,107,167,183,184,185,186,187,193,194,195,196,197].includes(i)){const door=[64,71,193,194,195,196,197].includes(i);if(door&&m&8)continue;if(door){const top=add(p,[0,1,0]);for(const d of DIR)n=Math.max(n,power(top,add(top,d)));}const powered=n>0,prev=this.doorPower.get(k)||false;if(prev!==powered){this.doorPower.set(k,powered);const next=i*16+((m&~4)|(powered?4:0));if(s!==next)w.set(...p,next);}}
  }
 }
}
module.exports={Redstone,source,TRACK};
