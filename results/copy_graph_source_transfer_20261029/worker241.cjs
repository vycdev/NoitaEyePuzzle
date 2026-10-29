'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const P=require('./provider241.cjs'),D=require('./detector241.cjs');
const {R,Q,Books,rng,shuffle,ids,sha,eq,assert,tree}=P;
const O=__dirname,G=path.join(O,'generated'),OPEN=[24,24,24,5,9,5,20,20,20],IDS=['TC','O3','Q4'];
function write(n,x){fs.writeFileSync(path.join(O,n),JSON.stringify(x,null,2)+'\n');}
function clock(stage){const s=JSON.parse(fs.readFileSync(path.join(O,'START.json'))),t=(Date.now()-Date.parse(s.utc))/1000;assert(t<12600,'hard deadline');const q={stage,utc:new Date().toISOString(),charged_seconds:t};fs.appendFileSync(path.join(O,'CLOCK.jsonl'),JSON.stringify(q)+'\n');process.stdout.write(JSON.stringify(q)+'\n');}
function graph(S,H){
 const offsets=[];let total=0;for(const s of S){offsets.push(total);total+=s.length;}
 const parent=new Int32Array(total),size=new Int32Array(total);for(let i=0;i<total;i++){parent[i]=i;size[i]=1;}
 const used=new Set();let rank=0;
 function find(i){let j=i;while(parent[j]!==j)j=parent[j];while(parent[i]!==i){const n=parent[i];parent[i]=j;i=n;}return j;}
 for(const h of H)for(let t=0;t<h.length;t++){
  const a=offsets[h.i]+h.start+t,b=offsets[h.j]+h.other_start+t;assert(a!==b&&a>=0&&b<total,'graph bounds');used.add(a);used.add(b);let u=find(a),v=find(b);
  if(u!==v){if(size[u]<size[v])[u,v]=[v,u];parent[v]=u;size[u]+=size[v];rank++;}
 }
 const J=new Set([...used].map(find)).size;assert(rank===used.size-J,'rank identity');return {R:used.size,J,rank};
}
function selection(){const a=P.library(),r=rng('source-selection',1),parts=['en','fi'].map(l=>shuffle(a.filter(q=>q.language===l).sort((a,b)=>a.trial-b.trial),r).slice(0,36));return ids(36).flatMap(j=>[parts[0][j],parts[1][j]]).map((q,g)=>({q,group:g,split:g<32?'train':g<64?'test':'pilot',trial:241000000+g}));}
function plans(s){return ids(6).map(c=>{const z=P.copyPlan(R.LENGTHS.map(n=>Array(n).fill(0)),c,s.group,'fixed-topology',true);return {c,K:z.K,lengths:z.lengths,packing_attempts:z.packing_attempts,events:z.events.map(({tokens,...e})=>e)};});}
function independent(s){const sk=Q.source(s.q.trial,'E'),b=Books.load()[s.q.trial%9],r=rng('independent-window',s.group),pt=sk.pt.map(x=>x.slice()),windows=[];
 for(let i=0;i<9;i++){const at=OPEN[i]+1,L=pt[i].length-at,start=r.below(b.text.length-L+1),tokens=Array.from(b.text.slice(start,start+L),x=>b.alphabet.indexOf(x));pt[i].splice(at,L,...tokens);windows.push({body:i,at,start,length:L});}
 eq(tree(pt),R.PREFIX);return {pt,alphabet:b.alphabet,book:sk.book,windows,skeleton:sk.pt,edits:[],attempts:1};}
function backgrounds(s){const out=[{condition:'I',...independent(s)}];for(const condition of 'ABCDE'){const b=P.edited(s.q,condition);if(condition==='A')eq(b.pt,s.q.pt);out.push({condition,...b});}return out;}
function apply(base,plan){const pt=base.map(s=>s.slice()),events=[];for(const e of plan.events){const tokens=pt[e.source_body].slice(e.source_start,e.source_start+e.length);pt[e.body].splice(e.at,e.length,...tokens);events.push({...e,tokens});}eq(tree(pt),R.PREFIX);return {pt,events};}
function keys(s,A){const tc=P.tcKey(s.trial,A);return [tc,P.otherKey('O3',tc,s.trial),P.otherKey('Q4',tc,s.trial)];}
function packet(s,b,plan,k){const z=apply(b.pt,plan),S=z.pt.map(w=>P.encode(k,w));eq(tree(S),R.PREFIX);S.forEach((w,i)=>eq(P.scatterDecode(k,w),z.pt[i]));const {H,cuts}=D.detect(S);return {uid:`${s.group}|${b.condition}|${plan.c}|${k.id}`,group:s.group,split:s.split,language:s.q.language,source_trial:s.q.trial,condition:b.condition,c:plan.c,id:k.id,K:plan.K,pt:z.pt,S,key:k,copy_events:z.events,background_sha:sha(b.pt),H,cuts,score:{...graph(S,H),P:H.length}};}
function prepare(){clock('stage1_before_authentication_selection_topology');const ss=selection(),books=Books.load();
 write('SELECTION.json',ss.map(s=>({group:s.group,split:s.split,trial:s.trial,source_trial:s.q.trial,language:s.q.language,book:s.q.book,source_sha:sha(s.q.pt)})));
 write('TOPOLOGY.json',ss.map(s=>({group:s.group,plans:plans(s)})));
 const fd=fs.openSync(path.join(G,'sources.jsonl'),'wx');let n=0;for(const s of ss){for(const b of backgrounds(s)){fs.writeSync(fd,JSON.stringify({group:s.group,source_trial:s.q.trial,language:s.q.language,...b})+'\n');n++;}}
 fs.closeSync(fd);write('SOURCE_PREPARATION.json',{status:'PASS',groups:ss.length,backgrounds:n,armA_exact_saved_replays:72,books:books.map(b=>({id:b.book,language:b.language,length:b.text.length}))});
 clock('stage1_checkpoint_sources_topologies_READY');}
function run(mode){clock('stage2_before_'+mode);const ss=selection().filter(s=>mode==='pilot'?s.group>=64:s.group<64),top=JSON.parse(fs.readFileSync(path.join(O,'TOPOLOGY.json'))),bg=new Map();
 for(const line of fs.readFileSync(path.join(G,'sources.jsonl'),'utf8').trim().split('\n')){const b=JSON.parse(line);bg.set(b.group+'|'+b.condition,b);}
 const fd=fs.openSync(path.join(G,mode+'_packets.jsonl'),'wx'),sf=fs.openSync(path.join(G,mode+'_scores.jsonl'),'wx');let n=0;
 for(const s of ss){const kk=keys(s,s.q.language==='en'?27:30),conds=mode==='pilot'||s.split==='test'?'IABCDE':'I';for(const condition of conds){const b=bg.get(s.group+'|'+condition);for(const plan of top.find(z=>z.group===s.group).plans){if(mode==='pilot'&&![0,4].includes(plan.c))continue;for(const k of kk){const z=packet(s,b,plan,k);fs.writeSync(fd,JSON.stringify(z)+'\n');const {pt,S,key,copy_events,H,cuts,...meta}=z;fs.writeSync(sf,JSON.stringify(meta)+'\n');n++;}}}if(s.group%8===7)clock(mode+'_progress_'+n);}
 fs.closeSync(fd);fs.closeSync(sf);assert(n===(mode==='pilot'?288:4032),'packet count');write(mode.toUpperCase()+'_IO.json',{read_exact:P.readPaths(),write_owned:O,one_serial_worker:true,Eye_reads:0});clock(mode+'_packets_closed_'+n);}
function replays(){clock('stage4_before_8_seed_replays');const wanted=[0,1,16,17,32,33,62,63],ss=selection().filter(s=>wanted.includes(s.group)),top=JSON.parse(fs.readFileSync(path.join(O,'TOPOLOGY.json'))),fd=fs.openSync(path.join(G,'replay_packets.jsonl'),'wx');let n=0;
 for(const s of ss){const kk=keys(s,s.q.language==='en'?27:30);for(const b of backgrounds(s)){if(s.split==='train'&&b.condition!=='I')continue;for(const p of top.find(z=>z.group===s.group).plans)for(const k of kk){fs.writeSync(fd,JSON.stringify(packet(s,b,p,k))+'\n');n++;}}}fs.closeSync(fd);write('REPLAY_GENERATION.json',{groups:wanted,packets:n});clock('stage4_replay_generation_checkpoint');}
function instrument(){const cases=[],out=(name,S,expected)=>{const {H,cuts}=D.detect(S);const g=graph(S,H);eq(g.rank,expected);cases.push({name,S,H,cuts,score:g,expected});};
 function word(r,n,offset){const a=[];while(a.length<n){let x=r.below(5)+offset;if(!a.length||x!==a[a.length-1])a.push(x);}return a;}
 for(let j=0;j<32;j++){const r=rng('instrument-positive',j),L=24+j,a=word(r,L,0);out('positive_'+j,[a,a.map(x=>x+10)],L);out('no_added_'+j,[a,word(r,L,10)],0);}
 for(const split of ['train','test'])for(let j=0;j<32;j++)for(let c=0;c<6;c++){const r=rng('ideal',split,j,c),K=[0,103,205,308,411,514][c],L=Math.ceil(K/2),a=word(r,L||80,0),S=K?[a,a.map(x=>x+10),a.slice(0,K-L).map(x=>x+20)]:[a,word(r,80,10),word(r,80,20)];out(`ideal|${split}|${j}|${c}`,S,K);}
 const fd=fs.openSync(path.join(G,'instrument.jsonl'),'wx');for(const q of cases)fs.writeSync(fd,JSON.stringify(q)+'\n');fs.closeSync(fd);write('INSTRUMENT_GENERATION.json',{status:'PASS',positive:32,no_added:32,ideal_train:192,ideal_test:192,known_ranks_exact:cases.length});}
if(require.main===module){const m=process.argv[2];if(m==='prepare')prepare();else if(['pilot','production'].includes(m))run(m);else if(m==='replay')replays();else if(m==='instrument')instrument();else throw Error('mode');}
module.exports={graph,apply,packet,selection,backgrounds,plans};
