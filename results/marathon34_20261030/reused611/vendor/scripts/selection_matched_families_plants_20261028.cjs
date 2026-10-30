// Supplied-key plants and selection-matched statistics. No Eye key/text fitting.
'use strict';
const fs=require('fs'),path=require('path');
const R=require('./related_text_models_20261025.cjs'),D=require('./isomorph_selection_matched_20261028.cjs');
const F=require('./family_discrimination_20261027.cjs'),M=require('./idea_marathon_5_20261028.cjs');
const N=require('./selection_matched_families_null_20261028.cjs');
const {clock,sha,read,put}=N,ROOT=R.ROOT,OUT=path.join(ROOT,'results/selection_matched_families_20261028'),GEN=path.join(OUT,'generated');
const SEED=202610281942,OPEN=[24,24,24,5,9,5,20,20,20],LAWS=read(path.join(OUT,'PROTOCOL.json')).laws;
const mod=x=>(x%83+83)%83,inv=x=>{for(let y=1;y<83;y++)if(mod(x*y)===1)return y;throw Error('inverse');};
function basis(rows,m){let a=rows.map(x=>x.map(mod)),rank=0,pivots=[];for(let c=0;c<m;c++){const p=a.findIndex((x,i)=>i>=rank&&x[c]);if(p<0)continue;[a[p],a[rank]]=[a[rank],a[p]];const v=inv(a[rank][c]);a[rank]=a[rank].map(x=>mod(x*v));for(let i=0;i<a.length;i++)if(i!==rank&&a[i][c]){const t=a[i][c];a[i]=a[i].map((x,j)=>mod(x-t*a[rank][j]));}pivots.push(c);rank++;}return {a:a.slice(0,rank),pivots};}
function reduce(v,b){v=v.map(mod);b.pivots.forEach((p,i)=>{const t=v[p];if(t)v=v.map((x,j)=>mod(x-t*b.a[i][j]));});return v;}
function rotation(H){const m=H.length;if(!m)return [0,0,0,0];const adj=R.ids(83).map(()=>[]),maps=[];H.forEach((h,g)=>{const M=new Int16Array(83).fill(-1);for(let [x,y]of h.arrows){adj[x].push([y,g,1]);adj[y].push([x,g,-1]);M[x]=y;}maps.push(M);});
 const pot=Array(83).fill(null),comp=Array(83).fill(-1),cycles=[];let cc=0;
 for(let root=0;root<83;root++)if(pot[root]===null&&adj[root].length){pot[root]=Array(m).fill(0);comp[root]=cc;const q=[root];for(let at=0;at<q.length;at++)for(let [y,g,sgn]of adj[q[at]]){const v=pot[q[at]].slice();v[g]+=sgn;if(pot[y]===null){pot[y]=v;comp[y]=cc;q.push(y);}else cycles.push(v.map((z,k)=>z-pot[y][k]));}cc++;}
 const b=basis(cycles,m),sizes=Array(cc).fill(0),signatures=new Map();for(let x=0;x<83;x++)if(comp[x]>=0){sizes[comp[x]]++;const s=comp[x]+':'+reduce(pot[x],b).join(',');signatures.set(s,(signatures.get(s)||0)+1);}
 const choose=n=>n*(n-1)/2,den=sizes.reduce((s,n)=>s+choose(n),0),forced=[...signatures.values()].reduce((s,n)=>s+choose(n),0);let fail=0,opps=0;
 for(let i=0;i<m;i++)for(let j=i+1;j<m;j++)for(let x=0;x<83;x++){const a=maps[i],z=maps[j];if(a[x]>=0&&z[x]>=0&&a[z[x]]>=0&&z[a[x]]>=0){opps++;fail+=+(a[z[x]]!==z[a[x]]);}}
 // Every detected map is an exact bijection, hence its within-map conflict rate is zero.
 return [forced/Math.max(1,den),b.a.length/m,0,fail/Math.max(1,opps)];
}
function features(S,H){const v=M.allStats(S,H),f3=rotation(H);return [v.s1.total,v.s1.extra,v.s1.extra5,v.s1.max_offsets,v.g.timed_closures,v.g.off_time_agreements,v.r.R4,...f3];}
let books;
function source(trial){if(!books){const P=read(path.join(OUT,'PROTOCOL.json'));books=P.source.books.map((b,i)=>{const c=read(path.join(GEN,'BOOK_'+b.book+'.json')),slots=R.shuffle(R.ids(Math.floor(c.text.length/200)).map(x=>x*200),R.A.rng(SEED+310000000+i*1009));return {...b,...c,slots};});}
 const bi=trial%9,book=books[bi],start=book.slots[Math.floor(trial/9)];R.assert(start!==undefined,'disjoint source exhausted');const r=R.A.rng(SEED+300000000+trial*107),A=book.alphabet.length,base=Array.from(book.text.slice(start,start+200),x=>book.alphabet.indexOf(x)),pt=R.LENGTHS.map(n=>base.slice(0,n));
 const pair=R.ids(9).map(()=>Array(9).fill(0));let k=0;for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[k++];
 for(let t=0;t<=24;t++){const parents=[],seen=new Set();for(let i=0;i<9;i++)if(!seen.has(i)){const p=R.ids(9).filter(j=>j===i||pair[i][j]>=t);p.forEach(j=>seen.add(j));parents.push(p);}for(let parent of parents){const groups=[],done=new Set();for(let i of parent)if(!done.has(i)){const g=parent.filter(j=>j===i||pair[i][j]>t);g.forEach(j=>done.add(j));groups.push(g);}if(groups.length>1){const letters=R.sample(R.ids(A),groups.length,r);groups.forEach((g,q)=>g.forEach(i=>pt[i][t]=letters[q]));}else if(parent.length>1){const value=pt[parent[0]][t];parent.forEach(i=>pt[i][t]=value);}}}
 for(let i=0;i<9;i++)for(let t=OPEN[i]+1;t<pt[i].length;t++)if(r.below(100)<12){let a=r.below(A-1);if(a>=pt[i][t])a++;pt[i][t]=a;}
 R.eq(pt.flatMap((s,i)=>pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);return {pt,c:{alphabet:book.alphabet},book:{id:book.book,language:book.language,start,source_case:trial}};
}
function key(fi,p,trial){const law=LAWS[fi],r=R.A.rng(SEED+400000000+fi*900001+70000000+trial*109);if(law==='nonabelian_letter_permutations')return R.key('full_xgak',p.c.alphabet.length,r,p.c);if(law==='pure_rotation'){const k=F.key('cycle83_swap1_100',p.c.alphabet.length,r,p.c);k.actions=k.read.map(()=>k.S.slice());k.declared_family='pure_rotation';return k;}return F.key(law,p.c.alphabet.length,r,p.c);}
function richest(H){const d=new Map();for(let h of H){const k=h.i+','+h.j;if(!d.has(k))d.set(k,new Set());d.get(k).add(h.offset);}const a=[...d].map(([pair,os])=>({pair:pair.split(',').map(Number),offsets:[...os].sort((a,b)=>a-b)}));a.sort((x,y)=>y.offsets.length-x.offsets.length||x.pair[0]-y.pair[0]||x.pair[1]-y.pair[1]);return a[0]||{pair:null,offsets:[]};}
function packet(fi,trial){const p=source(trial),k=key(fi,p,trial),S=p.pt.map(s=>F.encode(k,s));R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'doubles');S.forEach((s,j)=>R.eq(F.decode(k,s),p.pt[j]));const H=D.detect(S).canonical,v=features(S,H);return {p,k,S,H,v,richest:richest(H)};}
function run(fi){const law=LAWS[fi],start=Date.now();clock('stage2 before P2 '+law);const P=read(path.join(OUT,'PROTOCOL.json')),fr=read(path.join(OUT,'FREEZE.json'));R.assert(sha(fs.readFileSync(path.join(OUT,'PROTOCOL.json')))===fr.protocol_sha256);R.assert(sha(fs.readFileSync(path.join(ROOT,'scripts/isomorph_selection_matched_20261028.cjs')))===fr.detector_sha256);R.assert(read(path.join(OUT,'SOURCE_CAPACITY.json')).P1_status==='BLOCKED');R.assert(fs.existsSync(path.join(OUT,'P2_ALLOCATION_CLARIFICATION.json')));
 const file=path.join(GEN,'P2_'+law+'.jsonl'),fd=fs.openSync(file,'wx'),checks=[],validation=[],counts={};
 for(let trial=0;trial<4154;trial++){if(trial>=4096&&((trial<4114?(trial-4096):(trial-4114))%11!==fi))continue;if(trial%128===0){const c=clock('stage2 P2 '+law+' '+trial);R.assert(c.remaining_s>1200,'closeout reserve');console.log(JSON.stringify({law,trial,elapsed_s:(Date.now()-start)/1000}));}
  const x=packet(fi,trial),row={trial,book:x.p.book,v:x.v,richest:x.richest};if(trial<4096){fs.writeSync(fd,JSON.stringify(row)+'\n');counts[x.p.book.id]=(counts[x.p.book.id]||0)+1;}else validation.push({...row,kind:trial<4114?'power':'control',case_index:trial<4114?trial-4096:trial-4114,true_law:law});
  if(trial<18)checks.push({trial,book:x.p.book,plaintext:x.p.pt,key:x.k,S:x.S,H:x.H,v:x.v});
 }fs.closeSync(fd);put(path.join(GEN,'P2_'+law+'_CHECKS.json'),checks);put(path.join(GEN,'P2_'+law+'_VALIDATION.json'),validation);const bytes=fs.readFileSync(file);put(path.join(OUT,'COMPLETE_P2_'+law+'.json'),{law,prior:'P2',plants:4096,validation:validation.map(x=>({kind:x.kind,index:x.case_index})),book_counts:counts,all_exact_decryptions:true,all_opening_trees:true,all_no_doubles:true,decoded_characters:(4096+validation.length)*1027,seconds:(Date.now()-start)/1000,file:{path:path.relative(ROOT,file),bytes:bytes.length,sha256:sha(bytes)},implementation_sha256:sha(fs.readFileSync(__filename)),checkpoint:clock('stage2 P2 '+law+' checkpoint')});
}
module.exports={LAWS,rotation,features,source,key,richest,packet};if(require.main===module)run(+process.argv[2]);
