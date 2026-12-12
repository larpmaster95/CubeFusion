'use strict';
// Independently implemented Java 1.8-style local survival rules.
const {empty}=require('./inventory');
const item=(blockId,itemCount=1,itemDamage=0)=>({blockId,itemCount,itemDamage});
const blank=()=>({blockId:-1});
const count=i=>empty(i)?0:i.itemCount;
const same=(a,b)=>!empty(a)&&!empty(b)&&a.blockId===b.blockId&&(a.itemDamage||0)===(b.itemDamage||0)&&JSON.stringify(a.nbtData)===JSON.stringify(b.nbtData);
const withCount=(i,n)=>n>0?{...i,itemCount:n}:blank();
let data;try{data=require('minecraft-data')('1.8.9');}catch{}
const DURABILITY={256:250,257:250,258:250,259:64,261:384,267:250,268:59,269:59,270:59,271:59,272:131,273:131,274:131,275:131,276:1561,277:1561,278:1561,279:1561,283:32,284:32,285:32,286:32,290:59,291:131,292:250,293:1561,294:32,346:64,359:238};
function stackLimit(i){const id=i?.blockId;return data?.items[id]?.stackSize|| (id in DURABILITY||id>=298&&id<=317||[282,325,326,327,328,329,333,335,342,343,354,355,373,386,387,398,403,407,408,413,417,418,419].includes(id)?(id===325?16:1):[323,332,344,368,384,425].includes(id)?16:64);}
const FOOD={260:[4,2.4],282:[6,7.2],297:[5,6],319:[3,1.8],320:[8,12.8],322:[4,9.6],349:[2,.4],350:[5,6],357:[2,.4],360:[2,1.2],363:[3,1.8],364:[8,12.8],365:[2,1.2],366:[6,7.2],367:[4,.8],375:[2,3.2],391:[3,4.8],392:[1,.6],393:[5,7.2],394:[2,1.2],396:[6,14.4],400:[8,4.8],411:[3,1.8],412:[5,6],413:[10,12],423:[2,1.2],424:[6,9.6]};
const SMELT={4:1,12:20,14:266,15:265,17:263,162:263,19:19,56:264,73:331,82:172,87:405,129:388,153:406,319:320,337:336,349:350,363:364,365:366,392:393,411:412,423:424};
function smelt(i){if(empty(i)||!SMELT[i.blockId])return null;if(i.blockId===349&&i.itemDamage>1||i.blockId===19&&i.itemDamage!==1)return null;return item(SMELT[i.blockId],1,[17,162].includes(i.blockId)?1:i.blockId===349?i.itemDamage||0:0);}
function fuelTicks(i){if(empty(i))return 0;const id=i.blockId;if(id===327)return 20000;if(id===173)return 16000;if(id===263)return 1600;if(id===369)return 2400;if(id===280||id===6)return 100;if(id===72||id===126)return 150;if([5,17,47,53,54,58,85,96,107,134,135,136,146,162,163,164,183,184,185,186,187,188,189,190,191,192].includes(id))return 300;if([268,269,270,271,290,261,346].includes(id))return 200;return 0;}
function furnaceTick(f){let changed=false;const s=f.slots,out=smelt(s[0]);const can=!!out&&(empty(s[2])||same(s[2],out)&&count(s[2])<stackLimit(out));if(f.burn>0)f.burn--;if(can&&f.burn===0){const ticks=fuelTicks(s[1]);if(ticks){f.burn=f.total=ticks;s[1]=s[1].blockId===327?item(325):withCount(s[1],count(s[1])-1);changed=true;}}
 if(can&&f.burn>0){if(++f.cook>=200){f.cook=0;s[0]=withCount(s[0],count(s[0])-1);s[2]=withCount(out,count(s[2])+1);changed=true;}}else if(f.cook>0)f.cook=Math.max(0,f.cook-2);return changed;}
// Match trimmed grids, including horizontal mirror and metadata-sensitive wood/dyes.
const shaped=[];const add=(rows,keys,id,n=1,damage=0)=>shaped.push({rows,keys,output:item(id,n,damage)});
for(const [mat,ids] of [[5,[268,269,270,271,290]],[4,[272,273,274,275,291]],[265,[267,256,257,258,292]],[264,[276,277,278,279,293]],[266,[283,284,285,286,294]]]){
 const k={M:mat,S:280};for(const [i,p] of [['M','M','S'],['M','S','S'],['MMM',' S ',' S '],['MM','MS',' S'],['MM',' S',' S']].entries())add(p,k,ids[i]);}
for(const [mat,base] of [[334,298],[265,306],[264,310],[266,314]])for(const [i,p] of [['MMM','M M'],['M M','MMM','MMM'],['MMM','M M','M M'],['M M','M M']].entries())add(p,{M:mat},base+i);
add(['WWW'],{W:296},297);add(['CCC'],{C:4},44,6,3);add(['WWW'],{W:5},126,6);add(['SS','SS'],{S:12},24);add(['BB','BB'],{B:336},45);add(['CC','CC'],{C:337},82);add(['GG','GG'],{G:348},89);
for(const [mat,out] of [[265,42],[266,41],[264,57],[388,133],[331,152],[263,173],[351,22]])add(['MMM','MMM','MMM'],{M:mat===351?{id:351,damage:4}:mat===263?{id:263,damage:0}:mat},out);
add(['G G',' G '],{G:20},374,3);add(['GGG','GGG'],{G:20},102,16);add(['III','III'],{I:265},101,16);
add(['PPP','PSP','PPP'],{P:5,S:264},84);add(['PPP','BBB','PPP'],{P:5,B:340},47);
add(['P P','PPP'],{P:5},333);add(['I I','III'],{I:265},328);add(['I I',' I '],{I:265},325);add([' I','I '],{I:265},359);add([' I','F '],{I:265,F:318},259);add([' S ','SIS',' S '],{S:265,I:331},345);add([' G ','GRG',' G '],{G:266,R:331},347);
add(['RRR'],{R:338},339,3);add(['PPP','PPP',' S '],{P:5,S:280},323,3);add(['S S','SSS','S S'],{S:280},65,3);add(['  S',' SF','S F'],{S:280,F:287},346);

add(['SS','SS'],{S:332},80);
add(['PPP','PPP'],{P:5},96,2);add(['II','II'],{I:265},167);add(['II','II','II'],{I:265},330,3);add(['I I','ICI',' I '],{I:265,C:54},154);
add(['T','S'],{T:331,S:280},76);add(['S','C'],{S:280,C:4},69);add(['PP'],{P:5},72);add(['SS'],{S:1},70);add(['S'],{S:1},77);add(['P'],{P:5},143);

const shapeless=[[[352],351,3,15],[[338],353,1,0],[[340,288,351],386,1,0],[[339,339,339,334],340,1,0],[[369],377,2,0],[[41],266,9,0],[[42],265,9,0],[[57],264,9,0],[[133],388,9,0],[[152],331,9,0],[[173],263,9,0],[[22],351,9,4],[[266],371,9,0],[[371,371,371,371,371,371,371,371,371],266,1,0]];
function matchIngredient(i,k){return typeof k==='number'?i?.blockId===k:i?.blockId===k.id&&(i.itemDamage||0)===k.damage;}
function extraRecipe(grid){const side=Math.sqrt(grid.length);if(![2,3].includes(side))return null;const filled=grid.map((i,j)=>({i,j,x:j%side,y:Math.floor(j/side)})).filter(v=>!empty(v.i));if(!filled.length)return null;const x=Math.min(...filled.map(v=>v.x)),y=Math.min(...filled.map(v=>v.y)),w=Math.max(...filled.map(v=>v.x))-x+1,h=Math.max(...filled.map(v=>v.y))-y+1;const used=filled.map(v=>v.j);for(const r of shaped){if(!r.output.blockId||r.output.blockId===112||r.rows.length!==h||r.rows[0].length!==w)continue;for(const flip of [false,true]){let ok=true;for(let dy=0;dy<h;dy++)for(let dx=0;dx<w;dx++){const ch=r.rows[dy][flip?w-1-dx:dx],i=grid[(y+dy)*side+x+dx];if(ch===' '? !empty(i):!matchIngredient(i,r.keys[ch]))ok=false;}if(ok)return {output:{...r.output},used};}}
 const ids=filled.map(v=>v.i.blockId).sort((a,b)=>a-b).join(',');for(const [a,id,n,d] of shapeless)if(n>0&&a.slice().sort((a,b)=>a-b).join(',')===ids)return {output:item(id,n,d),used};return null;}
module.exports={item,blank,count,same,withCount,stackLimit,DURABILITY,FOOD,smelt,fuelTicks,furnaceTick,extraRecipe};
