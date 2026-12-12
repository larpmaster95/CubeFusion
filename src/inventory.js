'use strict';
const EMPTY={blockId:-1};
const empty=i=>!i||i.blockId<0||i.itemCount===0;
function wire(i){return empty(i)?{...EMPTY}:i;}
function customName(i){const display=i?.nbtData?.value?.display?.value||i?.nbtData?.display;const name=display?.Name?.value??display?.Name;return typeof name==='string'?name.replace(/§[0-9a-fk-or]/gi,'').replace(/[\x00-\x1f]/g,' ').slice(0,120):null;}
function armorPoints(slots){const values=[1,3,2,1,2,5,4,1,2,6,5,2,3,8,6,3,2,5,3,1];return [5,6,7,8].reduce((n,j)=>{const id=slots[j]?.blockId;return n+(Number.isInteger(id)&&id>=298&&id<=317&&(id-298)%4===j-5?values[id-298]:0);},0);}
function display(i){if(empty(i))return null;let name;try{const d=require('minecraft-data')('1.8.9');name=d.items[i.blockId]?.displayName||d.blocks[i.blockId]?.displayName;}catch{}return {id:i.blockId,count:i.itemCount||1,damage:i.itemDamage||0,name:customName(i)||name||'Item '+i.blockId};}
class Inventory{
 constructor(write,changed=()=>{}){this.write=write;this.changed=changed;this.reset();}
 reset(){this.windows=new Map([[0,[]]]);this.window=0;this.title='Player inventory';this.cursor=EMPTY;this.action=0;this.pending=null;this.message='';this.kind='player';this.properties={};this.revision=0;}
 get slots(){return this.windows.get(0);}
 open(p){this.window=p.windowId;this.title=p.windowTitle||p.inventoryType||'Container';this.containerSize=p.slotCount||0;this.kind=p.inventoryType||'container';this.properties={};this.windows.set(this.window,[]);this.pending=null;this.changed();}
 close(send=true){if(send)this.write('close_window',{windowId:this.window});this.windows.delete(this.window===0?-1:this.window);this.window=0;this.title='Player inventory';this.kind='player';this.properties={};this.pending=null;this.changed();}
 items(p){this.revision++;this.windows.set(p.windowId,p.items.slice());if(p.windowId===this.window&&this.window&&p.items.length>=36){const tail=p.items.slice(-36);for(let i=0;i<36;i++)this.slots[9+i]=tail[i];}this.changed();}
 set(p){this.revision++;if((p.windowId===-1||p.windowId===255)&&p.slot===-1)this.cursor=wire(p.item);else if(p.slot>=0){const w=this.windows.get(p.windowId);if(w){w[p.slot]=p.item;if(p.windowId===this.window&&this.window&&w.length>=36&&p.slot>=w.length-36)this.slots[9+p.slot-(w.length-36)]=p.item;}}this.changed();}
 openPlayer(){if(!this.window){this.write('client_command',{payload:2});this.changed();}}
 resultSlot(slot){return slot===2&&['minecraft:furnace','minecraft:anvil','minecraft:villager'].includes(this.kind)||slot===0&&(this.window===0||this.kind==='minecraft:crafting_table'||this.kind==='minecraft:crafting');}
 click(slot,button=0){const slots=this.windows.get(this.window);if(!slots||!Number.isInteger(slot)||slot<0||slot>=slots.length||this.pending||![0,1].includes(button))return false;
 const item=wire(slots[slot]),cursor=wire(this.cursor),action=this.action=(this.action+1)&32767;this.pending={windowId:this.window,action,slot,item,cursor,button,revision:this.revision};
 // Predict ordinary pickup/split/merge. Server's slot/cursor packets override prediction.
 const n=empty(item)?0:item.itemCount,c=empty(cursor)?0:cursor.itemCount;let limit=64;try{limit=require('minecraft-data')('1.8.9').items[cursor.blockId]?.stackSize||64;}catch{}
 const withCount=(v,k)=>k>0?{...v,itemCount:k}:{...EMPTY};const same=!empty(item)&&!empty(cursor)&&item.blockId===cursor.blockId&&(item.itemDamage||0)===(cursor.itemDamage||0)&&JSON.stringify(item.nbtData)===JSON.stringify(cursor.nbtData);
 if(this.resultSlot(slot)){if(n&&(!c||(same&&n+c<=limit))){this.cursor=withCount(item,n+c);slots[slot]={...EMPTY};}}
 else if(!c){const take=button?Math.ceil(n/2):n;this.cursor=withCount(item,take);slots[slot]=withCount(item,n-take);}
 else if(!n||same){const put=Math.min(button?1:c,Math.max(0,limit-n));slots[slot]=withCount(cursor,n+put);this.cursor=withCount(cursor,c-put);}
 else if(c<=limit){slots[slot]=cursor;this.cursor=item;}
 this.write('window_click',{windowId:this.window,slot,mouseButton:button,action,mode:0,item});this.changed();return true;}
 specialClick(slot,button,mode){const slots=this.windows.get(this.window);if(!slots||this.pending||!Number.isInteger(slot)||!Number.isInteger(button))return false;
 if(!((mode===1&&slot>=0&&slot<slots.length&&[0,1].includes(button))||(mode===2&&slot>=0&&slot<slots.length&&button>=0&&button<9)||(mode===4&&slot>=0&&slot<slots.length&&[0,1].includes(button))||(mode===0&&slot===-999&&[0,1].includes(button))))return false;
 const item=slot<0?EMPTY:wire(slots[slot]),action=this.action=(this.action+1)&32767;this.pending={windowId:this.window,action,slot,item,cursor:wire(this.cursor),button,revision:this.revision,special:true};
 // Do not speculate about server plugins, crafting outputs or stack transfers.
 this.write('window_click',{windowId:this.window,slot,mouseButton:button,action,mode,item:mode===1?item:EMPTY});this.changed();return true;}
 transaction(p){if(!p.accepted)this.write('transaction',{windowId:p.windowId,action:p.action,accepted:true});const t=this.pending;if(t&&t.action===p.action&&t.windowId===p.windowId){if(!t.special&&!p.accepted&&this.revision===t.revision){const slots=this.windows.get(t.windowId);if(slots)slots[t.slot]=t.item;this.cursor=t.cursor;}this.pending=null;this.message=p.accepted?'Click accepted':'Server rejected click; waiting for resync';}this.changed();}
 creative(slot,id,damage=0,count=64){if(!Number.isInteger(slot)||slot<9||slot>44||!Number.isInteger(id)||id<1||id>431||!Number.isInteger(damage)||damage<0||damage>32767||!Number.isInteger(count)||count<1||count>64)return false;const item={blockId:id,itemCount:count,itemDamage:damage,nbtData:undefined};this.write('set_creative_slot',{slot,item});this.slots[slot]=item;this.changed();return true;}
 state(){return {window:this.window,title:this.title,slots:Array.from(this.windows.get(this.window)||[],display),cursor:display(this.cursor),pending:!!this.pending,message:this.message};}
}
module.exports={Inventory,empty,wire,display,armorPoints};
