'use strict';
// One serial worker; no scientific analysis before the closed-output seal.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const F=require('./factory.cjs'),{E,ids,eq,sha,tagged,shuffle,books,baseKey,fullFactory}=F;
const detector=require('./detector.cjs'),nuller=require('./block_null.cjs');
const OUT=__dirname,ROOT=path.resolve(OUT,'../..'),GEN=path.join(OUT,'generated');
const lengths=[98,102,117,101,136,123,118,119,113],readers=['LF4','LF3','K0','TB3'];
const prefix=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20];
const lcp=(a,b)=>{let t=0;while(t<Math.min(a.length,b.length)&&a[t]===b[t])t++;return t;};
const tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>lcp(s,t)));
const nodes=[
 {o:2,children:[[0,1,2],[3,4,5,6,7,8]]},
 {o:5,children:[[3],[5],[4,6,7,8]]},
 {o:9,children:[[4],[6,7,8]]},
 {o:20,children:[[6],[7],[8]]},
 {o:24,children:[[0],[1],[2]]}
];
function natural(b,n,r){const start=r.below(b.text.length-n+1);return {start,values:Array.from(b.text.slice(start,start+n),c=>b.alphabet.indexOf(c))};}
function source(namespace,i){
 const trial=namespace+i,b=books[i%2],r=tagged(namespace,'source',trial),base=natural(b,160,r),pt=ids(9).map(()=>base.values.slice()),plans=[];
 for(const node of nodes){
  const parent=pt[node.children[0][0]].slice(),used=new Set();
  for(let c=0;c<node.children.length;c++){
   const children=node.children[c],sr=tagged(namespace,'branch',trial,node.o,c),u=sr.below(4),mode=u<2?'independent':u===2?'substitutions':'indels';
   let a=parent.slice(),details={};
   if(mode==='independent'){const z=natural(b,160-node.o,sr);a.splice(node.o,160-node.o,...z.values);details.start=z.start;}
   if(mode==='substitutions'){
    const k=sr.below(5),sites=shuffle(ids(159-node.o).map(t=>t+node.o+1),sr).slice(0,k);
    for(const t of sites){let v=sr.below(b.alphabet.length-1);if(v>=a[t])v++;a[t]=v;}
    details={k,sites};
   }
   if(mode==='indels'){
    const k=1+sr.below(2),edits=[];
    for(let j=0;j<k;j++){
     const t=node.o+1+sr.below(a.length-node.o-1),insert=!!sr.below(2);
     if(insert){const value=sr.below(b.alphabet.length);a.splice(t,0,value);edits.push({t,insert,value});}
     else{edits.push({t,insert,removed:a[t]});a.splice(t,1);}
    }
    if(a.length<160){const z=natural(b,160-a.length,sr);a.push(...z.values);details.padding_start=z.start;}
    a=a.slice(0,160);details={...details,k,edits};
   }
   // The published exact opening tree conditions the fork letters. Extra edit
   // counts above refer to the suffix strictly after this mandatory fork.
   const proposed=a[node.o];
   if(used.has(proposed)){const eligible=ids(b.alphabet.length).filter(v=>!used.has(v));a[node.o]=eligible[sr.below(eligible.length)];}
   used.add(a[node.o]);
   for(const child of children)pt[child]=a.slice();
   plans.push({opening:node.o,children,mode,proposed_fork:proposed,fork:a[node.o],...details});
  }
 }
 const cropped=pt.map((s,i)=>s.slice(0,lengths[i]));eq(tree(cropped),prefix);
 return {pt:cropped,plans,root_start:base.start,language:b.language,book:b.book,alphabet:b.alphabet};
}
// An independent inverse-location representation. The published engine uses
// position-to-face decks and temporary label transpositions instead.
function physical(k,input,decode=false){
 const A=k.read.length,N=k.deck.length,latin=k.id.startsWith('LF'),spare=ids(N).find(p=>!k.read.includes(p));
 const inv=k.actions.map(u=>{const v=Array(N);u.forEach((p,j)=>v[p]=j);return v;});
 let loc=Array(N);k.deck.forEach((v,p)=>loc[v]=p);let h=Array(latin?k.H:0).fill(0),last=-1;const out=[];
 for(const v of input){
  const sites=k.read.slice();if(last>=0&&sites.includes(loc[last]))sites[sites.indexOf(loc[last])]=spare;
  const g=h.reduce((x,y)=>x+y,0),j=decode?sites.indexOf(loc[v]):-1;if(decode&&j<0)throw Error('physical read bank');
  const a=decode?(latin?((g-j)%A+A)%A:j):v;
  if(a<0||a>=A)throw Error('physical decode');const index=latin?((g-a)%A+A)%A:a,c=decode?v:loc.indexOf(sites[index]);
  out.push(decode?a:c);last=c;loc=loc.map(p=>inv[a][p]);if(latin)h=h.slice(1).concat(a);
 }
 return out;
}
function histogram(s){const a=Array(83).fill(0);for(const v of s)a[v]++;return a;}
function nullAudit(S,T,H,P){
 eq(T.map(s=>s.length),lengths);eq(tree(T),prefix);
 const OPEN=[24,24,24,5,9,5,20,20,20];
 for(let i=0;i<9;i++){
  eq(histogram(S[i]),histogram(T[i]));eq(S[i].slice(0,OPEN[i]+1),T[i].slice(0,OPEN[i]+1));
  if(T[i].some((a,t)=>t&&a===T[i][t-1]))throw Error('null double');
 }
 for(const h of H)for(let t=0;t<h.length;t++){
  eq(T[h.i][h.start+t],P[S[h.i][h.start+t]]);eq(T[h.j][h.other_start+t],P[S[h.j][h.other_start+t]]);
 }
}
function run(stage,n,namespace){
 const dst=path.join(GEN,stage+'.jsonl'),fd=fs.openSync(dst,'wx'),begin=Date.now(),start=JSON.parse(fs.readFileSync(path.join(OUT,'START.json')));
 const deadline=Date.parse(start.utc)+12000*1000;let rows=0,chars=0;const modeCounts={},controls=[];
 const full=fullFactory();for(let j=0;j<8;j++){const q={m:16,level:3,c:.015673386,trial:namespace+j};eq(baseKey(q,j%2?30:27),full(q,j%2?30:27));}
 for(let i=0;i<n;i++){
  if(Date.now()>=deadline)throw Error('research deadline reserves 600s closeout');
  const trial=namespace+i,p=source(namespace,i),base=baseKey({m:16,level:3,c:.015673386,trial},p.alphabet.length);
  for(const plan of p.plans)modeCounts[plan.mode]=(modeCounts[plan.mode]||0)+1;
  for(const id of readers){
   const key=E.key(id,base,trial),eng=E.engine(key),S=[];let guards=0;
   for(const pt of p.pt){const z=eng.codec(pt);eq(eng.codec(z.out,true).out,pt);eq(physical(key,pt),z.out);eq(physical(key,z.out,true),pt);S.push(z.out);guards+=z.guards;chars+=pt.length;}
   eq(tree(S),prefix);eq(S.map(s=>s.length),lengths);if(S.some(s=>s.some((a,t)=>t&&a===s[t-1])))throw Error('double');
   const H=detector.detect(S).canonical,common={trial,index:i,fold:n===2?i:Math.floor(i/2)%8,truth:id,namespace,language:p.language,book:p.book};
   fs.writeSync(fd,JSON.stringify({...common,null:false,S,H,pt:p.pt,key,plans:p.plans,root_start:p.root_start,source_hash:sha(p.pt),key_hash:sha(key),guards})+'\n');rows++;
   const z=nuller.draw({S,H,trial,id,namespace});nullAudit(S,z.S,H,z.null_receipt.P);
   fs.writeSync(fd,JSON.stringify({...common,null:true,S:z.S,parent_hash:sha(S),null_receipt:z.null_receipt})+'\n');rows++;
   if(i<2)controls.push({trial,id,roundtrip_and_inverse_location_characters:1027,opening_tree:tree(S),blocks:H.length,null_changed:z.null_receipt.changed});
  }
  if((i+1)%8===0)process.stdout.write(JSON.stringify({stage,groups:i+1,n,rows,seconds:(Date.now()-begin)/1000})+'\n');
 }
 fs.closeSync(fd);
 const receipt={stage,n,namespace,rows,truth_groups:4*n,null_groups:4*n,characters_independently_encoded_and_decoded:chars,factory_equivalence_cases:8,seconds:(Date.now()-begin)/1000,branch_mode_counts:modeCounts,controls,books:books.map(({text,...b})=>({...b,normalized_length:text.length})),read_paths:[...F.seen].map(p=>path.relative(ROOT,p)).sort()};
 fs.writeFileSync(path.join(OUT,stage.toUpperCase()+'_WORKER.json'),JSON.stringify(receipt,null,2)+'\n',{flag:'wx'});
 process.stdout.write(JSON.stringify({stage,rows,seconds:receipt.seconds})+'\n');
}
module.exports={source,physical,tree,nullAudit};
if(require.main===module){const [stage,n,ns]=process.argv.slice(2);run(stage,+n,+ns);}
