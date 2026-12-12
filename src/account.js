'use strict';
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
function profileDir(){const d=path.join(os.homedir(),'.cubefusion','auth');fs.mkdirSync(d,{recursive:true,mode:0o700});return d;}
function validName(s){return typeof s==='string'&&/^[A-Za-z0-9_]{1,16}$/.test(s);}
function accountOptions(account,onCode){if(account?.mode==='offline'){if(!validName(account.name))throw Error('Invalid offline username');return {auth:'offline',username:account.name};}return {auth:'microsoft',username:'CubeFusionLocal',profilesFolder:profileDir(),disableChatSigning:true,onMsaCode:onCode};}
async function signIn(onCode,load){const {Authflow,Titles}=load?load():require('node:module').createRequire(require.resolve('minecraft-protocol'))('prismarine-auth');const flow=new Authflow('CubeFusionLocal',profileDir(),{authTitle:Titles.MinecraftNintendoSwitch,deviceType:'Nintendo',flow:'live'},onCode);const result=await flow.getMinecraftJavaToken({fetchProfile:true});if(!result.token||!validName(result.profile?.name)||!result.profile?.id)throw Error('Minecraft Java profile unavailable');return {name:result.profile.name,id:result.profile.id};}
if(require.main===module){signIn(d=>{const code=String(d.user_code||'');console.log(JSON.stringify({type:'device',code,uri:'https://www.microsoft.com/link'}));}).then(p=>console.log(JSON.stringify({type:'profile',...p}))).catch(()=>{console.log(JSON.stringify({type:'error',message:'Microsoft sign-in failed or Java Edition profile unavailable.'}));process.exitCode=1;});}
module.exports={accountOptions,validName,signIn,profileDir};
