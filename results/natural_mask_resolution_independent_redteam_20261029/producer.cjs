'use strict';
// Own source/arm adapter. Historical factories are imported, never modified.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..');
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs');
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const B=require(ROOT+'/scripts/repetition_structure_20261029.cjs');
const TC=require(ROOT+'/results/marathon18_late_resync_20261029/tc109.cjs');
const E=require(ROOT+'/results/marathon18_late_resync_20261029/encoders.cjs');
const LF=require(ROOT+'/results/lf_family_joint_card_20261029/encoders.cjs');
const OPEN=[24,24,24,5,9,5,20,20,20],ARMS=['TB3','FA16','SR12','LF4'];
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function rand(...tags){return R.A.rng(crypto.createHash('sha256').update(JSON.stringify([306000000,...tags])).digest().readUInt32LE(0));}
function splits(){let pair=Array.from({length:9},()=>Array(9).fill(0)),z=0,ans=[];
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[z++];
 for(let t=0;t<=24;t++){let remaining=new Set(R.ids(9));while(remaining.size){let i=remaining.values().next().value, members=R.ids(9).filter(j=>j===i||pair[i][j]>=t);members.forEach(j=>remaining.delete(j));let groups=[],todo=new Set(members);while(todo.size){let j=todo.values().next().value,g=members.filter(h=>h===j||pair[j][h]>t);g.forEach(h=>todo.delete(h));groups.push(g)}if(groups.length>1)ans.push({fork:t,members,children:groups});}}
 return ans;
}
function plan(trial){let base=Q.source(trial,'A'),book=B.load()[trial%9],events=[];
 for(let [index,f] of splits().entries()){let r=rand('fork',trial,index),start=r.below(book.text.length-48+1);events.push({...f,kind:'fork',index,at:f.fork+1,start,tokens:Array.from(book.text.slice(start,start+48),x=>book.alphabet.indexOf(x))});}
 for(let index=0;index<2;index++){let r=rand('extra',trial,index),start=r.below(book.text.length-24+1),tokens=Array.from(book.text.slice(start,start+24),x=>book.alphabet.indexOf(x)),n=r.below(4)===0?3:2,members=R.shuffle(R.ids(9),r).slice(0,n),lo=Math.max(...members.map(i=>OPEN[i]))+1,hi=Math.min(...members.map(i=>base.pt[i].length))-24;if(hi<lo)throw Error('geometry');events.push({kind:'extra',index,members,at:lo+r.below(hi-lo+1),start,tokens});}
 let base_key=TC.makeKey({m:16,level:3,c:.015673386,trial},base.alphabet.length);
 return {trial,language:trial%9<3?'en':'fi',book:base.book,alphabet:base.alphabet,base_pt:base.pt,baseline_events:base.events||[],events,base_key,base_key_hash:sha(base_key)};
}
function cell(plan,L,Qn){let pt=plan.base_pt.map(x=>x.slice());for(const e of plan.events){if(e.kind==='extra'&&e.index>=Qn)continue;let tokens=e.kind==='fork'?e.tokens.slice(0,L):e.tokens;for(const body of e.members)for(let k=0;k<tokens.length;k++){let t=e.at+k;if(t>OPEN[body]&&t<pt[body].length)pt[body][t]=tokens[k];}}
 R.eq(pt.map(x=>x.length),R.LENGTHS);R.eq(pt.flatMap((s,i)=>pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);return {...plan,pt,cell:`L${L}Q${Qn}`,L,quota:Qn,source_hash:sha(pt)};}
function encode(src){return ARMS.map(id=>{let k=(id==='LF4'?LF:E).key(id,src.base_key,src.trial), eng=(id==='LF4'?LF:E).engine(k),S=[],guards=[];for(const p of src.pt){let out=eng.codec(p);R.eq(eng.codec(out.out,true).out,p);S.push(out.out);guards.push(out.guards);}R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);return {trial:src.trial,cell:src.cell,id,language:src.language,book:src.book,pt:src.pt,S,key:k,guards,source_hash:src.source_hash,base_key_hash:src.base_key_hash,key_hash:sha(k)};});}
const [mode,infile,outfile]=process.argv.slice(2);const input=JSON.parse(fs.readFileSync(infile,'utf8'));const out=fs.openSync(outfile,'wx');
if(mode==='source'){for(const trial of input){let p=plan(trial);for(let L of [8,24,48])for(let q of [0,1,2])fs.writeSync(out,JSON.stringify(cell(p,L,q))+'\n');}}
else if(mode==='encode'){for(const p of input)for(const x of encode(p))fs.writeSync(out,JSON.stringify(x)+'\n');}else throw Error('bad mode');fs.closeSync(out);
