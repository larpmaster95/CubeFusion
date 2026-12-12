'use strict';
const fs=require('node:fs'),path=require('node:path');
// Only a private temporary folder supplied by the local launcher, never a remote path.
class Control{constructor(dir){this.dir=dir;this.seq=0;} chat(message){if(!this.dir)return;try{const file=path.join(this.dir,"chat.jsonl");if(fs.existsSync(file)&&fs.statSync(file).size>262144)fs.truncateSync(file,0);fs.appendFileSync(file,JSON.stringify(String(message).slice(0,4096))+"\n");}catch{}} state(value){if(!this.dir)return;try{const p=path.join(this.dir,'state.json');fs.writeFileSync(p+'.tmp',JSON.stringify(value));fs.renameSync(p+'.tmp',p);}catch{}} poll(handler){if(!this.dir)return;try{for(const name of fs.readdirSync(this.dir).filter(n=>/^action-[a-f0-9]+\.json$/.test(n)).slice(0,20)){const p=path.join(this.dir,name);let a;try{if(fs.statSync(p).size<4096)a=JSON.parse(fs.readFileSync(p,'utf8'));}finally{fs.unlinkSync(p);}if(a)handler(a);}}catch(e){console.error('Control:',e.message);}}}
module.exports={Control};
