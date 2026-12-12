'use strict';
// Interprets the versioned recipe data supplied by the existing minecraft-data
// dependency. No Minecraft executable or extracted Mojang bytecode is used.
let recipes;try{recipes=require('minecraft-data')('1.8.9').recipes;}catch{}
const {empty}=require('./inventory');
function ingredient(v){if(v==null)return null;if(Number.isInteger(v))return {id:v,metadata:-1,count:1};if(Array.isArray(v))return {id:v[0],metadata:v[1]??-1,count:1};if(typeof v==='object')return {id:v.id,metadata:v.metadata??-1,count:v.count??1};return null;}
function matches(i,k){return k==null?empty(i):!empty(i)&&i.blockId===k.id&&(k.metadata===-1||(i.itemDamage||0)===k.metadata)&&i.itemCount>=k.count;}
function item(k){return {blockId:k.id,itemDamage:Math.max(0,k.metadata),itemCount:k.count};}
function findRecipe(grid,source=recipes){if(!source)return null;const side=Math.sqrt(grid.length);if(![2,3].includes(side))return null;const filled=grid.map((i,j)=>({i,j,x:j%side,y:Math.floor(j/side)})).filter(v=>!empty(v.i));if(!filled.length)return null;const x=Math.min(...filled.map(v=>v.x)),y=Math.min(...filled.map(v=>v.y)),w=Math.max(...filled.map(v=>v.x))-x+1,h=Math.max(...filled.map(v=>v.y))-y+1;
 for(const r of Object.values(source).flat()){
  const out=ingredient(r?.result);if(!out||!Number.isInteger(out.id)||out.id<1||out.count<1||out.count>64)continue;let used=[],remainder=[];
  // Only one consumed item per cell is currently supported.
  if((r.inShape?.flat()||r.ingredients||[]).map(ingredient).some(k=>k&&k.count!==1))continue;
  if(Array.isArray(r.inShape)){
   const cells=[];for(let sy=0;sy<r.inShape.length;sy++)for(let sx=0;sx<r.inShape[sy].length;sx++)if(ingredient(r.inShape[sy][sx]))cells.push({x:sx,y:sy});if(!cells.length)continue;
   const minX=Math.min(...cells.map(v=>v.x)),minY=Math.min(...cells.map(v=>v.y));if(Math.max(...cells.map(v=>v.x))-minX+1!==w||Math.max(...cells.map(v=>v.y))-minY+1!==h)continue;
   for(const flip of [false,true]){let ok=true;used=[];remainder=[];for(let dy=0;dy<h;dy++)for(let dx=0;dx<w;dx++){const sx=minX+(flip?w-1-dx:dx),sy=minY+dy,k=ingredient(r.inShape[sy]?.[sx]),j=(y+dy)*side+x+dx;if(!matches(grid[j],k)){ok=false;continue;}if(k){used.push(j);const rem=ingredient(r.outShape?.[sy]?.[sx]);if(rem&&rem.id>0)remainder.push({slot:j,item:item(rem)});}}if(ok)break;used=[];}
   if(!used.length)continue;
  }else if(Array.isArray(r.ingredients)){
   const ks=r.ingredients.map(ingredient);if(ks.length!==filled.length||ks.some(k=>!k))continue;const match=(n,seen)=>{if(n===ks.length)return seen;for(const f of filled)if(!seen.includes(f.j)&&matches(f.i,ks[n])){const result=match(n+1,[...seen,f.j]);if(result)return result;}return null;};used=match(0,[]);if(!used)continue;
  }else continue;
  return {output:item(out),used,remainder};
 }return null;}
module.exports={findRecipe};
