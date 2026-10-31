process.stderr.write('769_KEY_ENTRY\n');
process.on('uncaughtException',e=>{process.stderr.write(e.stack+'\n');process.exit(1)});
process.on('SIGUSR2',()=>process.stderr.write(JSON.stringify({own_cpu:process.cpuUsage()})+'\n'));
require('../map_corner_redteam_20261031/keys759.cjs');
process.stderr.write(JSON.stringify({event:'769_KEY_DONE',own_cpu:process.cpuUsage()})+'\n');
