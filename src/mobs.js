'use strict';
// Original local creature simulation; not a port of vanilla entity AI.
const {item}=require('./survival-rules');
const TYPES={50:{hp:20,speed:.105,hostile:true,drop:289},51:{hp:20,speed:.10,hostile:true,drop:352},52:{hp:16,speed:.13,hostile:true,drop:287},54:{hp:20,speed:.115,hostile:true,drop:367},90:{hp:10,speed:.085,drop:319},91:{hp:8,speed:.08,drop:35},92:{hp:10,speed:.08,drop:363},93:{hp:4,speed:.10,drop:365}};
const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z), byte=a=>Math.round(a*256/360)&255;
const pass=new Set([0,6,8,9,31,32,37,38,39,40,50,55,59,63,65,66,69,70,72,75,76,77,78,83,93,94,104,105,106,111,115,131,132,141,142,143,147,148,149,150,157,171,175]);
class Mobs {
 constructor(w){this.w=w;this.list=new Map();this.next=2;this.rng=(w.seed>>>0)||0x6d2b79f5;}
 random(){let n=this.rng;n^=n<<13;n^=n>>>17;n^=n<<5;this.rng=n>>>0;return this.rng/4294967296;}
 free(x,y,z){return pass.has(this.w.state(Math.floor(x),Math.floor(y),Math.floor(z))>>>4);}
 fits(x,y,z){return this.free(x,y+.01,z)&&this.free(x,y+1,z);}
 floor(x,z,guess){for(let y=Math.min(254,Math.floor(guess)+5);y>=Math.max(1,Math.floor(guess)-9);y--)if(this.fits(x,y,z)&&!this.free(x,y-.1,z))return y;return null;}
 spawn(type,x,y,z){if(!TYPES[type]||this.list.size>=48||![x,y,z].every(Number.isFinite)||!this.fits(x,y,z))return null;const e={id:this.next++,type,x,y,z,hp:TYPES[type].hp,yaw:0,dir:this.random()*Math.PI*2,turn:0,attackAt:0,hurtAt:-100,vY:0};this.list.set(e.id,e);this.w.emitPacket('spawn_entity_living',{entityId:e.id,type,x:Math.floor(x*32),y:Math.floor(y*32),z:Math.floor(z*32),yaw:0,pitch:0,headPitch:0,velocityX:0,velocityY:0,velocityZ:0,metadata:[]});return e;}
 remove(e){this.list.delete(e.id);this.w.emitPacket('entity_destroy',{entityIds:[e.id]});}
 tick(){const w=this.w,night=w.time%24000>=13000&&w.time%24000<23000;if(w.time%80===0&&this.list.size<16){const angle=this.random()*Math.PI*2,r=12+this.random()*15,x=Math.floor(w.pos.x+Math.cos(angle)*r)+.5,z=Math.floor(w.pos.z+Math.sin(angle)*r)+.5,y=this.floor(x,z,w.pos.y);const types=night?[50,51,52,54]:[90,91,92,93];if(y!==null)this.spawn(types[Math.floor(this.random()*types.length)],x,y,z);}
  for(const e of this.list.values()){const t=TYPES[e.type],d=dist(e,w.pos);if(d>72){this.remove(e);continue;}const chase=t.hostile&&w.mode===0&&w.hp>0&&d<18;
   if(chase){e.dir=Math.atan2(w.pos.z-e.z,w.pos.x-e.x);}else if(w.time>=e.turn){e.dir=this.random()*Math.PI*2;e.turn=w.time+30+Math.floor(this.random()*90);}
   const speed=chase?(d>1.6?t.speed:0):(w.time%100<65?t.speed*.6:0);let x=e.x+Math.cos(e.dir)*speed,z=e.z+Math.sin(e.dir)*speed;const ground=this.floor(x,z,e.y);
   if(this.fits(x,e.y,z)&&ground!==null&&ground>=e.y-3){e.x=x;e.z=z;}else if(ground!==null&&ground>e.y&&ground<=e.y+1&&this.fits(x,ground,z)){e.x=x;e.z=z;e.y=ground;}else e.turn=0;
   if(this.free(e.x,e.y-.05,e.z)){e.vY=Math.max(-.7,(e.vY-.08)*.98);let ny=e.y+e.vY;if(!this.free(e.x,ny,e.z)){e.y=Math.floor(ny)+1;e.vY=0;}else e.y=ny;}else e.vY=0;
   e.yaw=Math.atan2(-Math.cos(e.dir),Math.sin(e.dir))*180/Math.PI;
   if(chase&&d<1.8&&w.time>=e.attackAt){e.attackAt=w.time+20;w.hp=Math.max(0,w.hp-2);w.health();w.emitPacket('animation',{entityId:e.id,animation:0});}
   if(w.time%2===0)w.emitPacket('entity_teleport',{entityId:e.id,x:Math.floor(e.x*32),y:Math.floor(e.y*32),z:Math.floor(e.z*32),yaw:byte(e.yaw),pitch:0,onGround:e.vY===0});
  }
 }
 attack(target){const w=this.w,e=this.list.get(target);if(!e||w.hp<=0||dist(e,w.pos)>4||w.time-e.hurtAt<10)return false;e.hurtAt=w.time;const held=w.slots[36+w.held]?.blockId;const damage=({268:5,272:6,267:7,276:8,283:5})[held]||1;e.hp-=damage;if(e.hp<=0){if(w.mode===0){w.add(item(TYPES[e.type].drop));w.sync();}this.remove(e);}return true;}
}
module.exports={Mobs,TYPES};
