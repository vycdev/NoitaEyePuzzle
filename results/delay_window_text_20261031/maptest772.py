print('772_MAP_TEST_LAUNCH_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,pathlib,shutil
root=pathlib.Path(__file__).resolve().parents[2]
script="console.log('772_NODE_MAP_TEST_ENTRY');process.on('uncaughtException',e=>{console.error(e.stack);process.exit(1)});process.on('exit',c=>console.log(JSON.stringify({event:'772_NODE_MAP_TEST_EXIT',code:c,own_cpu_usage:process.cpuUsage()})));require("+repr(str(root/'tests/test_research_map.cjs'))+");"
os.execv(shutil.which('node'),['node','-e',script])
