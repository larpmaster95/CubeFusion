'use strict';
// Local declarative client add-ons. No executable scripts or server-provided mods.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
function loadMods(dir=path.join(os.homedir(),'.cubefusion','mods')){const cfg={scoreboard:true,showTitles:true};let files;try{files=fs.readdirSync(dir).filter(n=>/^[\w.-]+\.json$/.test(n)).sort().slice(0,64);}catch{return cfg;}for(const name of files){try{const p=path.join(dir,name),st=fs.lstatSync(p);if(!st.isFile()||st.size>8192)continue;const m=JSON.parse(fs.readFileSync(p,'utf8'));if(m.api!==1)continue;for(const k of ['scoreboard','showTitles'])if(typeof m.hud?.[k]==='boolean')cfg[k]=m.hud[k];}catch{}}return cfg;}
module.exports={loadMods};
