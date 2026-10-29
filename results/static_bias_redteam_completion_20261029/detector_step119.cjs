'use strict';
const fs=require('fs'),readline=require('readline');
const D=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts/marathon8b_detector_20261029.cjs');
const path='/Users/vycdev/code/NoitaEyePuzzle-lane2/results/finite_m_card_s2_20261029/generated/main_packets.jsonl';
(async()=>{let out=[];for await(const line of readline.createInterface({input:fs.createReadStream(path)})){const q=JSON.parse(line);if(q.law!=='m8'||q.trial<92100000||q.trial>=92100016)continue;const H=D.detect(q.S).canonical;out.push({law:q.law,trial:q.trial,S:q.S,H,saved_hits_match:JSON.stringify(H)===JSON.stringify(q.H)});}fs.writeFileSync('results/static_bias_redteam_completion_20261029/generated/detector_packets.jsonl',out.map(JSON.stringify).join('\n')+'\n');console.log(JSON.stringify({n:out.length,hit_replays:out.filter(x=>x.saved_hits_match).length}));})();
