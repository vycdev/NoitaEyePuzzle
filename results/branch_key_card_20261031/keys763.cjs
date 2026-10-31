process.stderr.write('KEYS763\n');
process.on('uncaughtException',e=>{process.stderr.write(e.stack+'\n');process.exit(1)});
const fs=require('fs'),path=require('path'),readline=require('readline');
const B=require('../branch_return_20261031/machine761.cjs');
const P='/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030',V=P+'/generated/closure/vendor/results/marathon31_delayed_commit_20261030';
const M=require(P+'/machine740.cjs'),TC=require(V+'/tc109.cjs'),Core=require(V+'/core.cjs');
async function main(){for await(const line of readline.createInterface({input:process.stdin,crlfDelay:Infinity})){const q=JSON.parse(line),core=Core.key('RA12',TC.makeKey({m:16,level:3,c:.015673386,trial:q.trial},q.A),q.trial),out={K0:M.key('K0',core,q.A,q.trial),R_6_3:M.key('R_6_3',core,q.A,q.trial),K0_BRANCH:B.branchKey(q.A,q.trial)};process.stdout.write(JSON.stringify(out)+'\n')}}main();
