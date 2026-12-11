'use strict';
const net=require('node:net');const {Session}=require('./session');const {native}=require('./blocks');
function start({port=25566,createClient}={}){let current;const server=net.createServer(s=>{if(current&&!current.closed){s.end();return;}current=new Session(s,createClient||((options)=>require('minecraft-protocol').createClient(options)));});server.listen(port,'127.0.0.1',()=>console.log(`CubeFusion ready at 127.0.0.1:${server.address().port} | decoder: ${native?'C':'JS'}`));server.on('error',e=>console.error(e.message));return server;}
if(require.main===module){const port=Number(process.env.CUBEFUSION_PORT||25566);if(!Number.isInteger(port)||port<1||port>65535)throw Error('Invalid local port');const s=start({port});process.on('SIGINT',()=>{s.close();process.exit(0);});}
module.exports={start};
