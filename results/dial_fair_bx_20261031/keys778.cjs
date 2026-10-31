process.stderr.write('778_KEY_ENTRY\n');
process.on('uncaughtException',e=>{process.stderr.write(e.stack+'\n');process.exit(1)});
const fs778=require('fs'), write778=fs778.writeSync;let count778=0;
function clock778(){const c=process.cpuUsage();if(process.env.CPU778_PATH)fs778.writeFileSync(process.env.CPU778_PATH,String((c.user+c.system)/1e6));}
clock778();fs778.writeSync=function(...args){const z=write778.apply(this,args);if(++count778%128===0)clock778();return z;};
require('../map_corner_redteam_20261031/keys759.cjs');
clock778();process.stderr.write(JSON.stringify({event:'778_KEY_DONE',own_cpu:process.cpuUsage()})+'\n');
