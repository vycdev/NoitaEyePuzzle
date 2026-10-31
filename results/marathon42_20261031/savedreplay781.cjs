console.log('781_NODE_REPLAY_ENTRY');
const fs=require('fs'),path=require('path');
process.env.EDIT_NAMESPACE='751000000'; // Historical replay only; fresh781 sources retain781.
const P='/Users/vycdev/code/NoitaEyePuzzle-lane3/results/flat_arm_redteam_20261030',F=require(P+'/factory751.cjs'),S=require(path.resolve(P,'../sticky_class_dose_20261030/source748.cjs'));
const hb=()=>fs.writeFileSync(process.env.HEARTBEAT_PATH,String((process.cpuUsage().user+process.cpuUsage().system)/1e6));hb();setInterval(hb,10000).unref();
const [input,output]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(input)),fd=fs.openSync(output,'w');
for(const q of jobs){const s=S.make('BASELINE',q.trial);fs.writeSync(fd,JSON.stringify({trial:q.trial,source:s,keys:Object.fromEntries(q.arms.map(a=>[a,a==='K0_LOW'?F.low(s.A,q.language,q.trial):F.build(a,s.A,q.trial)]))})+'\n');}fs.closeSync(fd);
