'use strict';
// Original protocol-47 gameplay helpers. All multiplayer results remain server-authoritative.
let data;try{data=require('minecraft-data')('1.8.9');}catch{}
const PICK=[270,274,257,278,285],AXE=[271,275,258,279,286],SHOVEL=[269,273,256,277,284];
const SPEED=[2,4,6,8,12];
const STONE=new Set([1,4,14,15,16,21,22,23,24,41,42,43,44,45,48,49,52,56,57,61,62,67,73,74,79,87,98,108,109,112,113,114,116,117,118,121,128,129,130,133,139,145,152,153,155,156,158,159,172,173,174,179,180,181,182]);
const WOOD=new Set([5,17,25,47,53,54,58,64,72,84,85,86,91,96,107,125,126,134,135,136,146,162,163,164,183,184,185,186,187,188,189,190,191,192,193,194,195,196,197]);
const DIRT=new Set([2,3,12,13,60,78,80,82,88,110]);
const HARD={1:1.5,2:.6,3:.5,4:2,5:2,7:-1,12:.5,13:.6,17:2,18:.2,20:.3,26:.2,30:4,35:.8,49:50,56:3,58:2.5,78:.1,80:.2,95:.3,166:-1};
function enchant(item,id){const list=item?.nbtData?.value?.ench?.value?.value;return Array.isArray(list)?Number(list.find(e=>e.id?.value===id)?.lvl?.value||0):0;}
function miningDamage(state,item,{ground=true,water=false,haste=0,fatigue=0,aqua=false}={}){
 const id=state>>>4, tool=item?.blockId??-1,block=data?.blocks[id];const hardness=block?.hardness??HARD[id]??2;
 if(!id||hardness<0||[7,166].includes(id))return 0;if(hardness===0)return 1;
 let speed=1,harvest=!STONE.has(id),i;
 if(STONE.has(id)&&(i=PICK.indexOf(tool))>=0){speed=SPEED[i];harvest=![14,15,21,49,56,73,74,129].includes(id)||([15,21].includes(id)?[1,2,3].includes(i):id===49?i===3:[2,3].includes(i));}
 if(WOOD.has(id)&&(i=AXE.indexOf(tool))>=0)speed=SPEED[i];if(DIRT.has(id)&&(i=SHOVEL.indexOf(tool))>=0)speed=SPEED[i];
 if(tool===359&&[18,30,35,106,161].includes(id))speed=id===35?5:15;
 if(id===30&&[267,268,272,276,283].includes(tool))speed=15;
 if(block?.harvestTools)harvest=!!block.harvestTools[tool];
 if(speed>1){const e=enchant(item,32);if(e>0)speed+=e*e+1;}
 speed*=1+.2*Math.max(0,haste);if(fatigue>0)speed*=[1,.3,.09,.0027,.00081][Math.min(4,fatigue)];
 if(!ground)speed/=5;if(water&&!aqua)speed/=5;return speed/hardness/(harvest?30:100);
}
function effectLevel(effects,id){return effects?.get(id)?.level||0;}
function movementModifiers(effects){return {speed:Math.max(0,1+.2*effectLevel(effects,1)-.15*effectLevel(effects,2)),jump:.42+.1*effectLevel(effects,8)};}
module.exports={miningDamage,movementModifiers,effectLevel};
