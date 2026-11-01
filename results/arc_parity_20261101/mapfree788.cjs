process.stderr.write('788_MAPFREE_ENTRY\n');process.on('uncaughtException',e=>{process.stderr.write(e.stack+'\n');process.exit(1)});
const fs=require('fs'),text=fs.readFileSync(__dirname+'/keys788.cjs','utf8');
const body=text.slice(text.indexOf('function mapfree'),text.indexOf('for(let i=0;i<jobs.length;i++)'));eval(body);
const jobs=JSON.parse(fs.readFileSync(process.argv[2])),fd=fs.openSync(process.argv[3],'wx');
for(const q of jobs){const sources=mapfree(q);fs.writeSync(fd,JSON.stringify({trial:q.trial,index:q.index,sources})+'\n');const c=process.cpuUsage();if(process.env.HEARTBEAT_PATH)fs.writeFileSync(process.env.HEARTBEAT_PATH,String((c.user+c.system)/1e6));}fs.closeSync(fd);
