'use strict';
const chars=require('../assets/cp437.json');const reverse=new Map(chars.map((c,i)=>[c,i]));
function encode(s){return Buffer.from(Array.from(String(s),c=>{const cp=c.codePointAt(0);return cp>=32&&cp<127?cp:reverse.get(cp)||63;}));}
function decode(b){return Array.from(b,v=>String.fromCodePoint(chars[v]||32)).join('');}
module.exports={encode,decode};
