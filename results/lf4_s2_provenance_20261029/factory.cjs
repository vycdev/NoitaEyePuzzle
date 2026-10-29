'use strict';
// Task-owned wrapper; only the pinned synthetic factory closure and nine books.
const fs=require('fs'),crypto=require('crypto'),path=require('path');
const manifest=JSON.parse(fs.readFileSync(path.join(__dirname,'INPUTS.json'))),allowed=new Map(manifest.paths.map(x=>[x.path,x]));
for(const [p,x] of allowed){let b=fs.readFileSync(p);if(b.length!==x.bytes||crypto.createHash('sha256').update(b).digest('hex')!==x.sha256)throw Error('pin '+p);}
const oldread=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'&&path.isAbsolute(p)&&!allowed.has(path.resolve(p)))throw Error('unlisted read '+p);return oldread.call(this,p,...args)};
const root='/Users/vycdev/code/NoitaEyePuzzle';
const R=require(root+'/scripts/related_text_models_20261025.cjs');
const B=require(root+'/scripts/repetition_structure_20261029.cjs');
const P=require(root+'/scripts/fingerprint_catalogue_20261029.cjs');
const F=require(root+'/results/marathon18_late_resync_20261029/source.cjs');
const E=require(root+'/results/lf_family_joint_card_20261029/encoders.cjs');
const OPEN=[24,24,24,5,9,5,20,20,20], same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
let baseline=null;const original=P.source;
P.source=function(trial,dose){
 if(dose!==0)throw Error('unsupported dose');const answer=original(trial,dose);
 const b=B.load()[trial%9],r=R.A.rng(202610292314+300000000+trial*107),A=b.alphabet.length;
 const start=r.below(b.text.length-400),base=Array.from(b.text.slice(start,start+400),x=>b.alphabet.indexOf(x));
 const pt=R.LENGTHS.map(n=>base.slice(0,n)),writes=[];
 for(let i=0;i<9;i++)for(let t=0;t<pt[i].length;t++)writes.push({kind:'base',body:i,at:t,value:pt[i][t],source:start+t});
 let pair=R.ids(9).map(()=>Array(9).fill(0)),k=0;for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[k++];
 for(let t=0;t<=24;t++){
  let seen=new Set();for(let i=0;i<9;i++)if(!seen.has(i)){
   let parent=R.ids(9).filter(j=>j===i||pair[i][j]>=t);parent.forEach(j=>seen.add(j));
   let groups=[],done=new Set();for(let a of parent)if(!done.has(a)){let g=parent.filter(j=>j===a||pair[a][j]>t);g.forEach(j=>done.add(j));groups.push(g);}
   if(groups.length>1){let letters=R.sample(R.ids(A),groups.length,r);groups.forEach((g,q)=>g.forEach(j=>{pt[j][t]=letters[q];writes.push({kind:'fork',body:j,at:t,value:letters[q]});}));}
   else if(parent.length>1){let v=pt[parent[0]][t];parent.forEach(j=>{pt[j][t]=v;writes.push({kind:'inherited_fork',body:j,at:t,value:v,from:parent[0]});});}
  }
 }
 for(let i=0;i<9;i++)for(let t=OPEN[i]+1;t<pt[i].length;t++)if(r.below(100)<12){let a=r.below(A-1);if(a>=pt[i][t])a++;pt[i][t]=a;writes.push({kind:'base_edit',body:i,at:t,value:a});}
 if(start!==answer.book.start||!same(pt,answer.pt))throw Error('baseline audit mismatch');
 baseline={writes,pt,start};return answer;
};
const trial=Number(process.argv[2]);if(!Number.isSafeInteger(trial)||trial<336000000)throw Error('bad trial');
const packet=F.packet({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage:'336'});
if(!baseline)throw Error('baseline not intercepted');
const corpus=B.load()[trial%9];
const pt=baseline.pt.map(x=>x.slice()),provenance=pt.map(x=>x.map(()=>null)),overwritten=pt.map(x=>x.map(()=>false)),be3=pt.map(x=>x.map(()=>false)),writes=baseline.writes;
for(const e of packet.baseline_events){for(let k=0;k<e.tokens.length;k++){let t=e.at+k;if(corpus.alphabet.indexOf(corpus.text[e.source+k])!==e.tokens[k])throw Error('motif coordinate mismatch');pt[e.body][t]=e.tokens[k];provenance[e.body][t]=[e.phrase,e.source+k];writes.push({kind:'motif',body:e.body,at:t,value:e.tokens[k],phrase:e.phrase,source:e.source+k});}}
for(const e of packet.edits){for(const body of e.members)for(let k=0;k<e.L;k++){let t=e.at+k;if(corpus.alphabet.indexOf(corpus.text[e.start+k])!==e.tokens[k])throw Error('BE3 coordinate mismatch');overwritten[body][t] ||= provenance[body][t]!==null;provenance[body][t]=null;be3[body][t]=true;pt[body][t]=e.tokens[k];writes.push({kind:'BE3',body,at:t,value:e.tokens[k],source:e.start+k});}}
if(!same(pt,packet.pt))throw Error('source chronology mismatch');
const k8=E.key('K0',packet.key,trial),kl=E.key('LF4',packet.key,trial);
for(const field of ['deck','read','actions','S','regionF','regionN','favorites'])if(!same(k8[field],kl[field]))throw Error('arm key differs '+field);
process.stdout.write(JSON.stringify({trial,language:trial%9<3?'en':'fi',book:packet.book,pt,key:k8,provenance,be3,overwritten,writes,edits:packet.edits,rejected_plans:packet.rejected_plans,rejections:packet.rejections,attempts:packet.structural_attempts})+'\n');
