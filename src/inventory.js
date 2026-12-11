'use strict';
const EMPTY={blockId:-1};
const empty=i=>!i||i.blockId<0||i.itemCount===0;
function wire(i){return empty(i)?{...EMPTY}:i;}
function display(i){if(empty(i))return null;let name;try{const d=require('minecraft-data')('1.8.9');name=d.items[i.blockId]?.displayName||d.blocks[i.blockId]?.displayName;}catch{}return {id:i.blockId,count:i.itemCount||1,damage:i.itemDamage||0,name:name||'Item '+i.blockId};}
class Inventory{
 constructor(write,changed=()=>{}){this.write=write;this.changed=changed;this.reset();}
 reset(){this.windows=new Map([[0,[]]]);this.window=0;this.title='Player inventory';this.cursor=EMPTY;this.action=0;this.pending=null;this.message='';}
 get slots(){return this.windows.get(0);}
 open(p){this.window=p.windowId;this.title=p.windowTitle||p.inventoryType||'Container';this.containerSize=p.slotCount||0;this.windows.set(this.window,[]);this.pending=null;this.changed();}
 close(send=true){if(this.window&&send)this.write('close_window',{windowId:this.window});this.windows.delete(this.window===0?-1:this.window);this.window=0;this.title='Player inventory';this.pending=null;this.changed();}
 items(p){this.windows.set(p.windowId,p.items.slice());if(p.windowId===this.window&&this.window&&p.items.length>=36){const tail=p.items.slice(-36);for(let i=0;i<36;i++)this.slots[9+i]=tail[i];}this.changed();}
 set(p){if((p.windowId===-1||p.windowId===255)&&p.slot===-1)this.cursor=wire(p.item);else if(p.slot>=0){const w=this.windows.get(p.windowId);if(w){w[p.slot]=p.item;if(p.windowId===this.window&&this.window&&w.length>=36&&p.slot>=w.length-36)this.slots[9+p.slot-(w.length-36)]=p.item;}}this.changed();}
 click(slot,button=0){const slots=this.windows.get(this.window);if(!slots||!Number.isInteger(slot)||slot<0||slot>=slots.length||this.pending||![0,1].includes(button))return false;
 // Standard pickup click. Server provides authoritative slot/cursor corrections.
 const item=wire(slots[slot]);const action=this.action=(this.action+1)&32767;this.pending={windowId:this.window,action,slot,item,cursor:wire(this.cursor),button};this.write('window_click',{windowId:this.window,slot,mouseButton:button,action,mode:0,item});this.changed();return true;}
 transaction(p){if(!p.accepted)this.write('transaction',{windowId:p.windowId,action:p.action,accepted:true});const t=this.pending;if(t&&t.action===p.action&&t.windowId===p.windowId){this.pending=null;this.message=p.accepted?'Click accepted':'Server rejected click; waiting for resync';}this.changed();}
 creative(slot,id,damage=0,count=64){if(!Number.isInteger(slot)||slot<9||slot>44||!Number.isInteger(id)||id<1||id>409||!Number.isInteger(damage)||damage<0||damage>32767||!Number.isInteger(count)||count<1||count>64)return false;const item={blockId:id,itemCount:count,itemDamage:damage,nbtData:undefined};this.write('set_creative_slot',{slot,item});this.slots[slot]=item;this.changed();return true;}
 state(){return {window:this.window,title:this.title,slots:Array.from(this.windows.get(this.window)||[],display),cursor:display(this.cursor),pending:!!this.pending,message:this.message};}
}
module.exports={Inventory,empty,wire,display};
