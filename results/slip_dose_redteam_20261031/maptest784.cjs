process.stderr.write('784_MAP_TEST_NODE_ENTRY\n');
const fs=require('fs');
const hb=()=>{const c=process.cpuUsage();if(process.env.HEARTBEAT_PATH)fs.writeFileSync(process.env.HEARTBEAT_PATH,String((c.user+c.system)/1e6));};hb();process.once('exit',hb);
require('../../tests/test_research_map.cjs');
