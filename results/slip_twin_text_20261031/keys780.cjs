process.stderr.write('780_KEY_ENTRY\n');
'use strict';
process.on('SIGUSR2',()=>process.stderr.write(JSON.stringify({own_cpu:process.cpuUsage()})+'\n'));
require('../map_corner_redteam_20261031/keys759.cjs');
process.stderr.write(JSON.stringify({event:'780_KEY_DONE',own_cpu:process.cpuUsage()})+'\n');
