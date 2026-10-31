process.stderr.write('766_KEY_ENTRY\n');
'use strict';
const path=require('path');
process.on('SIGUSR2',()=>process.stderr.write(JSON.stringify({own_cpu:process.cpuUsage()})+'\n'));
require(path.resolve(__dirname,'../map_corner_redteam_20261031/keys759.cjs'));
process.stderr.write(JSON.stringify({event:'766_KEY_DONE',own_cpu:process.cpuUsage()})+'\n');
