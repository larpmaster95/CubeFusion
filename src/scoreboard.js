'use strict';
const {packet}=require('./native-ui');const {encode}=require('./charset');
const clean=s=>String(s??'').replace(/§([0-9a-f])/gi,'&$1').replace(/§[k-or]/gi,'').slice(0,60);
class Scoreboard {
 constructor(){this.objectives=new Map();this.scores=new Map();this.teams=new Map();this.sidebar='';this.last='';}
 update(n,p){switch(n){
 case 'scoreboard_objective':if(p.action===1){this.objectives.delete(p.name);this.scores.delete(p.name);if(this.sidebar===p.name)this.sidebar='';}else if(p.action===0||p.action===2){if(this.objectives.size<128||this.objectives.has(p.name))this.objectives.set(p.name,p.displayText);}break;
 case 'scoreboard_display_objective':if(p.position===1)this.sidebar=p.name;break;
 case 'scoreboard_score':if(p.action===1){if(p.scoreName)this.scores.get(p.scoreName)?.delete(p.itemName);else for(const m of this.scores.values())m.delete(p.itemName);}else if(p.action===0){if(!this.scores.has(p.scoreName)&&this.scores.size<128)this.scores.set(p.scoreName,new Map());const m=this.scores.get(p.scoreName);if(m&&(m.size<1024||m.has(p.itemName)))m.set(p.itemName,p.value);}break;
 case 'scoreboard_team':{if(p.mode===1){this.teams.delete(p.team);break;}let t=this.teams.get(p.team);if(p.mode===0&&this.teams.size<1024){t={prefix:'',suffix:'',players:new Set()};this.teams.set(p.team,t);}if(!t)break;if(p.mode===0||p.mode===2){t.prefix=p.prefix||'';t.suffix=p.suffix||'';}for(const name of (p.players||[]).slice(0,1024)){if(p.mode===4)t.players.delete(name);else if(t.players.size<1024){for(const other of this.teams.values())other.players.delete(name);t.players.add(name);}}break;}
 }}
 lines(){if(!this.sidebar||!this.objectives.has(this.sidebar))return [];const scores=this.scores.get(this.sidebar)||new Map();const rows=[...scores].filter(([n])=>!n.startsWith('#')).sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0])).slice(0,15).map(([name,val])=>{const t=[...this.teams.values()].find(t=>t.players.has(name));return clean((t?.prefix||'')+name+(t?.suffix||'')+' &c'+val);});return [clean(this.objectives.get(this.sidebar)),...rows];}
 packets(){const lines=this.lines(),sig=JSON.stringify(lines);if(sig===this.last)return [];this.last=sig;return [...lines.map((s,i)=>packet(51,b=>{b[1]=i;encode(s).copy(b,2,0,60);})),packet(52,b=>b[1]=lines.length)];}
}
module.exports={Scoreboard};
