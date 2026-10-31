process.stderr.write('784_KEY_NODE_ENTRY\n');
'use strict';
const fs=require('fs');
const origWrite=fs.writeSync,fd=process.env.HEARTBEAT_PATH?fs.openSync(process.env.HEARTBEAT_PATH,'w'):null;
const hb=()=>{if(fd!==null){const cpu=process.cpuUsage();fs.ftruncateSync(fd,0);origWrite(fd,String((cpu.user+cpu.system)/1e6),0,'utf8');}};hb();
fs.writeSync=(...args)=>{hb();return origWrite(...args);};
process.on('SIGUSR2',hb);
require('../map_corner_redteam_20261031/keys759.cjs');hb();
