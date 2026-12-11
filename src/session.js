'use strict';
const C=require('./classic');const {World}=require('./world');const B=require('./blocks');const fs=require('node:fs');const path=require('node:path');const os=require('node:os');
const W=96,H=256;const L=32,LH=16;
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);
function address(s){const m=/^(\[[0-9a-f:]+\]|[a-z0-9][a-z0-9.-]*)(?::(\d{1,5}))?$/i.exec(s);if(!m)throw Error('Use hostname[:port] or [IPv6]:port');const port=m[2]?+m[2]:25565;if(port<1||port>65535)throw Error('Invalid port');return {host:m[1].replace(/^\[|\]$/g,''),port};}
function plain(v){if(typeof v==='string')return v;if(Array.isArray(v))return v.map(plain).join('');if(v&&typeof v==='object')return (v.text||v.translate||'')+(v.with?' '+plain(v.with):'')+plain(v.extra||[]);return '';}
function chatText(s){try{return plain(JSON.parse(s));}catch{return String(s);}}
function local(p,ox,oz){return {...p,x:p.x-ox,z:p.z-oz};}
function profileDir(){const d=path.join(os.homedir(),'.cubefusion','auth');fs.mkdirSync(d,{recursive:true,mode:0o700});return d;}
class Session{
 constructor(socket,createClient){this.socket=socket;this.createClient=createClient;this.world=new World();this.entities=new Map();this.names=new Map();this.shown=new Map();this.inventory=[];this.held=0;this.active=false;this.ready=false;this.loaded=false;this.generation=0;this.name='Player';this.mode=0;this.tick=setInterval(()=>this.update(),50);this.ping=setInterval(()=>this.send(Buffer.from([1])),8000);this.parser=new C.Parser(p=>this.packet(p));socket.setNoDelay(true);socket.on('data',b=>{try{this.parser.feed(b);}catch(e){this.disconnect('Protocol error');console.error(e.message);}});socket.on('error',()=>this.close());socket.on('close',()=>this.close());}
 send(b){if(!this.socket.destroyed){if(this.socket.writableLength>16*1024*1024){this.socket.destroy();return;}this.socket.write(b);}}
 say(s){s=String(s).replace(/§[0-9a-fk-or]/gi,'').replace(/[\r\n]/g,' ');for(let i=0;i<s.length;i+=64)this.send(C.msg(s.slice(i,i+64).replace(/&$/,'')));}
 disconnect(s){this.send(Buffer.concat([Buffer.from([14]),C.fixed(s)]));this.socket.end();}
 close(){if(this.closed)return;this.closed=true;clearInterval(this.tick);clearInterval(this.ping);this.stop();}
 stop(){this.generation++;const old=this.mc;this.mc=null;this.active=false;this.ready=false;this.loaded=false;this.world.clear();this.entities.clear();this.names.clear();this.pos=null;this.inventory=[];this.held=0;this.dirty=false;this.everLoaded=false;this.onGround=false;this.death=false;this.pendingPos=null;if(old){try{old.end('Left CubeFusion');}catch{}}}
 sendMap(b,w,h,d,p){for(const id of this.shown.values())this.send(Buffer.from([12,id]));this.shown.clear();for(const packet of C.mapPackets(b,w,h,d))this.send(packet);this.send(C.spawn(255,this.name,p));this.ignoreUntil=Date.now()+400;}
 lobby(){this.stop();const b=Buffer.alloc(L*L*LH);for(let z=0;z<L;z++)for(let x=0;x<L;x++){b[z*L+x]=7;b[(L+z)*L+x]=2;if(x===0||z===0||x===L-1||z===L-1)b[(2*L+z)*L+x]=20;}this.sendMap(b,L,LH,L,{x:16.5,y:2,z:16.5,yaw:180,pitch:0});this.say('&bCubeFusion &f| Minecraft Java 1.8');this.say('&e/mc join <host[:port]> &f- Microsoft sign-in and play');this.say('&e/mc help &f- commands');}
 packet(p){if(!this.identified){if(p[0]!==0||p[1]!==7){this.disconnect('Classic protocol 7 required');return;}this.identified=true;this.name=C.text(p.subarray(2,66)).replace(/[^A-Za-z0-9_]/g,'').slice(0,16)||'Player';this.send(C.identify('CubeFusion | Minecraft 1.8','-hax Type /mc join <server>'));this.lobby();return;}
 switch(p[0]){case 0:return;case 13:this.command(C.text(p.subarray(2)));return;case 8:this.move(p);return;case 5:this.edit(p);return;}}
 command(s){const a=s.trim().split(/\s+/);if(a[0].toLowerCase()!=='/mc'){if(this.ready&&s.length)this.write('chat',{message:s.slice(0,100)});else this.say('Use /mc join <server> first.');return;}switch((a[1]||'help').toLowerCase()){
 case 'join':try{if(a.length!==3)throw Error('Usage: /mc join <host[:port]>');this.join(address(a[2]));}catch(e){this.say(e.message);}break;
 case 'leave':this.lobby();break;
 case 'help':this.say('/mc join <host[:port]> | /mc leave | /mc status');this.say('/mc slot <1-9> | /mc respawn | /mc refresh');this.say('Microsoft account login uses your browser.');break;
 case 'status':this.say(this.active?(this.ready?'Java connected: '+this.remote:'Connecting: '+this.remote):'Minecraft lobby');this.say('Chunk decoder: '+(B.native?'native C':'JavaScript fallback'));if(this.pos)this.say('XYZ '+[this.pos.x,this.pos.y,this.pos.z].map(x=>x.toFixed(1)).join(' '));break;
 case 'slot':{const n=Number(a[2]);if(this.ready&&Number.isInteger(n)&&n>=1&&n<=9){this.held=n-1;this.write('held_item_slot',{slotId:this.held});this.say('Java hotbar slot '+n);}else this.say('Usage while connected: /mc slot <1-9>');break;}
 case 'respawn':if(this.ready&&this.death)this.write('client_command',{payload:0});break;
 case 'refresh':if(this.ready&&this.pos)this.rebuild();break;
 default:this.say('Unknown command. /mc help');}}
 join(target){this.lobby();this.active=true;this.remote=target.host+':'+target.port;this.say('Connecting to '+this.remote+' (Java 1.8.9)');const g=this.generation;let c;try{c=this.createClient({host:target.host,port:target.port,version:'1.8.9',auth:'microsoft',username:'CubeFusionLocal',profilesFolder:profileDir(),onMsaCode:data=>{if(g!==this.generation)return;console.log('Microsoft sign-in: visit the official Microsoft device login page shown by the authentication provider.');console.log(data.message||`${data.verification_uri||'https://www.microsoft.com/link'} code: ${data.user_code||''}`);this.say('&eSign in using the private code in the bridge terminal.');}});}catch(e){this.say('Could not start Minecraft connection.');console.error(e.message);this.lobby();return;}this.mc=c;
 c.on('error',e=>{if(g!==this.generation)return;console.error('Minecraft error:',e.message);this.say('Minecraft connection error. See terminal.');this.lobby();});
 c.on('end',r=>{if(g!==this.generation)return;this.lobby();this.say('Minecraft disconnected: '+String(r||'').slice(0,160));});
 c.on('packet',(p,m)=>{if(g!==this.generation)return;try{this.java(p,m.name);}catch(e){console.error('Packet '+m.name+': '+e.message);this.say('Bridge packet error; disconnected.');this.lobby();}});
 }
 write(n,p){if(this.mc&&this.ready)this.mc.write(n,p);}
 java(p,n){switch(n){
 case 'login': if(p.entityId===undefined)return;this.ready=true;this.mode=p.gameMode&7;this.dimension=p.dimension;this.say('&aMinecraft login successful. Receiving world...');this.write('settings',{locale:'en_US',viewDistance:6,chatFlags:0,chatColors:true,skinParts:127});this.write('custom_payload',{channel:'MC|Brand',data:Buffer.from([10,...Buffer.from('CubeFusion')])});break;
 case 'position':{if(!this.ready)return;const old=this.pos||{x:0,y:0,z:0,yaw:0,pitch:0};const f=p.flags||0;this.pos={x:p.x+(f&1?old.x:0),y:p.y+(f&2?old.y:0),z:p.z+(f&4?old.z:0),yaw:p.yaw+(f&8?old.yaw:0),pitch:p.pitch+(f&16?old.pitch:0)};this.pendingPos=null;this.write('position_look',{...this.pos,onGround:false});if(this.loaded&&this.inside(this.pos,8)){this.send(C.teleport(255,local(this.pos,this.ox,this.oz)));this.ignoreUntil=Date.now()+400;}else{this.loaded=false;this.rebuildAt=Date.now()+900;}break;}
 case 'map_chunk':{if(!this.ready)return;const data=p.chunkData||p.data;if(!Buffer.isBuffer(data))throw Error('Missing chunk data');this.world.load(p.x,p.z,p.bitMap,data,p.groundUp);this.chunkChanged(p.x,p.z);break;}
 case 'map_chunk_bulk':this.world.bulk(p.meta,p.data,p.skyLightSent);for(const c of p.meta)this.chunkChanged(c.x,c.z);break;
 case 'block_change':this.change(p.location,p.type);break;
 case 'multi_block_change':for(const r of p.records)this.change({x:p.chunkX*16+(r.horizontalPos>>4),y:r.y,z:p.chunkZ*16+(r.horizontalPos&15)},r.blockId);break;
 case 'chat':this.say(chatText(p.message));break;
 case 'kick_disconnect':case 'disconnect':{const reason=chatText(p.reason||'Disconnected');this.lobby();this.say(reason);break;}
 case 'respawn':this.dimension=p.dimension;this.mode=p.gamemode&7;this.world.clear();this.entities.clear();this.loaded=false;this.pos=null;this.pendingPos=null;this.death=false;break;
 case 'game_state_change':if(p.reason===3)this.mode=p.gameMode&7;break;
 case 'update_health':if(p.health!==this.health||p.food!==this.food){this.health=p.health;this.food=p.food;this.say(`&cHP ${p.health.toFixed(1)}/20 &eFood ${p.food}/20`);}if(p.health<=0){this.death=true;this.say('Type /mc respawn');}else this.death=false;break;
 case 'player_info':if(p.action===0||p.action==='add_player')for(const v of p.data)this.names.set(v.uuid,v.name);break;
 case 'named_entity_spawn':this.entities.set(p.entityId,{name:this.names.get(p.playerUUID)||'Player',x:p.x/32,y:p.y/32,z:p.z/32,yaw:p.yaw*360/256,pitch:p.pitch*360/256});break;
 case 'rel_entity_move':case 'entity_move_look':case 'entity_look':{const e=this.entities.get(p.entityId);if(!e)return;if(p.dX!==undefined){e.x+=p.dX/32;e.y+=p.dY/32;e.z+=p.dZ/32;}if(p.yaw!==undefined){e.yaw=p.yaw*360/256;e.pitch=p.pitch*360/256;}break;}
 case 'entity_teleport':{const e=this.entities.get(p.entityId);if(e)Object.assign(e,{x:p.x/32,y:p.y/32,z:p.z/32,yaw:p.yaw*360/256,pitch:p.pitch*360/256});break;}
 case 'entity_destroy':for(const id of p.entityIds)this.entities.delete(id);break;
 case 'window_items':if(p.windowId===0)this.inventory=p.items.slice();break;
 case 'set_slot':if(p.windowId===0&&p.slot>=0)this.inventory[p.slot]=p.item;break;
 case 'held_item_slot':this.held=p.slot;break;
 case 'open_window':this.say('Inventory GUI is not supported in this build.');this.write('close_window',{windowId:p.windowId});break;
 case 'resource_pack_send':this.write('resource_pack_receive',{hash:p.hash,result:1});this.say('Server resource pack declined: not supported.');break;
 }}
 inside(p,m=0){return p.x>=this.ox+m&&p.x<this.ox+W-m&&p.z>=this.oz+m&&p.z<this.oz+W-m&&p.y>=0&&p.y<H;}
 chunkChanged(x,z){if(this.loaded&&x*16>=this.ox&&x*16<this.ox+W&&z*16>=this.oz&&z*16<this.oz+W){this.dirty=true;this.dirtyAt=Date.now()+600;}}
 change(p,s){this.world.set(p.x,p.y,p.z,s);if(this.loaded&&this.inside(p))this.send(C.block(p.x-this.ox,p.y,p.z-this.oz,B.mapState(s)));}
 rebuild(){if(!this.pos||!this.world.has(this.pos.x,this.pos.z))return;const x=Math.floor(this.pos.x/16)*16-48,z=Math.floor(this.pos.z/16)*16-48;this.ox=x;this.oz=z;this.sendMap(this.world.snapshot(x,z,W),W,H,W,local(this.pos,x,z));this.loaded=true;this.dirty=false;this.pendingPos=null;if(!this.everLoaded)this.say('Java world ready. /mc help');this.everLoaded=true;}
 move(p){if(!this.loaded||!this.ready||this.death||Date.now()<this.ignoreUntil)return;const v={x:p.readInt16BE(2)/32+this.ox,y:(p.readInt16BE(4)-51)/32,z:p.readInt16BE(6)/32+this.oz,yaw:C.yawToJava(p[8]),pitch:clamp(C.pitchToJava(p[9]),-90,90)};if(!this.inside(v)||!this.world.has(v.x,v.z)||dist(v,this.pos)>3){this.send(C.teleport(255,local(this.pos,this.ox,this.oz)));this.ignoreUntil=Date.now()+200;return;}this.pendingPos=v;}
 update(){if(!this.ready||!this.pos)return;const now=Date.now();if(!this.loaded){if(now>=(this.rebuildAt||0)&&this.world.has(this.pos.x,this.pos.z))this.rebuild();return;}
 if(this.pendingPos){this.pos=this.pendingPos;this.pendingPos=null;const p=this.pos;const floor=this.world.get(Math.floor(p.x),Math.floor(p.y-0.05),Math.floor(p.z));const ground=![0,6,8,9,10,11,37,38,39,40].includes(floor)&&Math.abs(p.y-Math.round(p.y))<0.08;this.onGround=ground;this.write('position_look',{...p,onGround:ground});this.lastMove=now;}
 else if(now-(this.lastMove||0)>1000){this.write('position_look',{...this.pos,onGround:this.onGround||false});this.lastMove=now;}
 if(!this.inside(this.pos,16)||(this.dirty&&now>=this.dirtyAt)){this.rebuild();return;}this.syncEntities();}
 syncEntities(){for(const [eid,id] of this.shown){const e=this.entities.get(eid);if(!e||!this.inside(e)){this.send(Buffer.from([12,id]));this.shown.delete(eid);}}
 const used=new Set(this.shown.values());for(const [eid,e] of this.entities){if(!this.inside(e))continue;let id=this.shown.get(eid);const p=local(e,this.ox,this.oz);if(id===undefined){for(id=0;id<127&&used.has(id);id++);if(id===127)break;used.add(id);this.shown.set(eid,id);this.send(C.spawn(id,e.name,p));}else this.send(C.teleport(id,p));}}
 edit(p){if(!this.loaded||!this.ready)return;const x=p.readUInt16BE(1),y=p.readUInt16BE(3),z=p.readUInt16BE(5);if(x>=W||y>=H||z>=W)return;const v={x:x+this.ox,y,z:z+this.oz};const revert=()=>this.send(C.block(x,y,z,this.world.get(v.x,y,v.z)));revert();if(this.mode!==1){this.say('Block editing currently supports creative mode only.');return;}if(dist({...this.pos,y:this.pos.y+1.62},{x:v.x+.5,y:v.y+.5,z:v.z+.5})>5)return;
 if(p[7]===0){this.write('block_dig',{status:0,location:v,face:1});return;}
 const t=p[8],item=this.inventory[36+this.held];if(!item||item.blockId<=0||item.blockId>197||B.mapState((item.blockId<<4)|(item.itemDamage||0))!==t){this.say('Select a matching Java hotbar item using /mc slot.');return;}
 const faces=[[0,1,0],[0,-1,0],[0,0,1],[0,0,-1],[1,0,0],[-1,0,0]];for(let dir=0;dir<6;dir++){const [dx,dy,dz]=faces[dir],q={x:v.x+dx,y:v.y+dy,z:v.z+dz};if(q.y<0||q.y>=H||!this.world.has(q.x,q.z)||!this.world.get(q.x,q.y,q.z))continue;this.write('block_place',{location:q,direction:dir,heldItem:item,cursorX:8,cursorY:8,cursorZ:8});return;}}
}
module.exports={Session,address,chatText,local};
