console.log('769_MAP_TEST_ENTRY');
process.on('uncaughtException',e=>{console.error(e.stack);process.exit(1)});
const fs=require('fs'),path=require('path'),crypto=require('crypto'),D=__dirname,G=path.join(D,'generated');
const st=process.cpuUsage(),original=process.stdout.write.bind(process.stdout);let output='';
process.stdout.write=function(chunk,...args){output+=String(chunk);return original(chunk,...args)};
process.on('exit',code=>{fs.writeFileSync(path.join(G,'map_tests.log'),output);const tests=(output.match(/tests\s+(\d+)/)||[])[1],fail=(output.match(/fail\s+(\d+)/)||[])[1];const passed=code===0&&tests==='11'&&fail==='0';fs.writeFileSync(path.join(D,'CHECK_NODE.json'),JSON.stringify({status:passed?'PASS':'FAIL',exit:code,tests:Number(tests),fail:Number(fail),own_cpu:process.cpuUsage(st),log_sha256:crypto.createHash('sha256').update(output).digest('hex')},null,2)+'\n');if(!passed)process.exitCode=1;original('769_NODE_CPU '+JSON.stringify(process.cpuUsage(st))+'\n')});
require(path.join(D,'../../tests/test_research_map.cjs'));
