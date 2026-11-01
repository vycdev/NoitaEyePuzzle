process.stderr.write('788_CAP_REPLAY_ENTRY\n');process.on('uncaughtException',e=>{process.stderr.write(e.stack+'\n');process.exit(1)});
const fs=require('fs'),crypto=require('crypto'),path=require('path'),P=path.resolve(__dirname,'../eye_map_source_20261030'),M=require(P+'/machine740.cjs'),V=P+'/generated/closure/vendor/results/marathon31_delayed_commit_20261030',TC=require(V+'/tc109.cjs'),Core=require(V+'/core.cjs'),ids=n=>Array.from({length:n},(_,i)=>i);
const text=fs.readFileSync(__dirname+'/keys788.cjs','utf8'),original=text.slice(text.indexOf('function orbitOrder'),text.indexOf('function mapfree'));
const old="return {not_built:true,reason:'core8 cap',letter:a,trial,nf,nn,attempt}",replacement="return {not_built:true,reason:'core8 cap',letter:a,trial,nf,nn,attempt,completed_letter_attempts:k.core_attempts,completed_letter_pairs:k.core_pairs,WF,WN,cycles:o.cycles}";
if(!original.includes(old))throw Error('frozen cap return changed');
const rebuilt=original.replace(old,replacement);eval(rebuilt);const out=[];
function beat(){const c=process.cpuUsage();if(process.env.HEARTBEAT_PATH)fs.writeFileSync(process.env.HEARTBEAT_PATH,String((c.user+c.system)/1e6));}beat();
for(const [trial,A]of [[788010000,27],[788010001,30]]){const b=TC.makeKey({m:16,level:3,c:.015673386,trial},A);for(const [nf,nn]of [[14,13],[21,20]]){const q=dial(b,trial,nf,nn);if(!q.not_built||q.attempt!==100001)throw Error('cap replay changed');out.push(q);beat();}}
fs.writeFileSync(__dirname+'/K0A_ATTEMPTS_REPLAY.json',JSON.stringify({rows:out,source_function_sha256:crypto.createHash('sha256').update(original).digest('hex'),only_added_partial_receipt_fields:true,retained_rejection_iterations:100000},null,2)+'\n');
