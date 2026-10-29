'use strict';
// One serial worker; no scientific analysis before the closed-output seal.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const F=require('./factory.cjs'),{E,ids,eq,sha,tagged,shuffle,books,baseKey,fullFactory}=F;
const detector=require('./detector.cjs'),nuller=require('./block_null.cjs');
const OUT=__dirname,ROOT=path.resolve(OUT,'../..'),GEN=process.env.LAYOUT_GEN || path.join(OUT,'generated');
const lengths=[98,102,117,101,136,123,118,119,113],readers=['LF4','LF3','K0','TB3'];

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
function source(namespace,i,depths=[2,5,9,20,24],lens=lengths){
 const trial=namespace+i,b=books[i%2],r=tagged(namespace,'source',trial),base=natural(b,160,r),pt=ids(9).map(()=>base.values.slice()),plans=[];
 for(const [ni,original] of nodes.entries()){
  const node={...original,o:depths[ni]};
  const parent=pt[node.children[0][0]].slice(),used=new Set();
  for(let c=0;c<node.children.length;c++){
   const children=node.children[c],sr=tagged(namespace,'branch',trial,original.o,c),u=sr.below(4),mode=u<2?'independent':u===2?'substitutions':'indels';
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
 const cropped=pt.map((s,i)=>s.slice(0,lens[i]));eq(tree(cropped),targets(depths));
 return {pt:cropped,plans,root_start:base.start,language:b.language,book:b.book,alphabet:b.alphabet};
}
function targets(depths){let p=Array.from({length:9},()=>Array(9).fill(null));for(let n=0;n<nodes.length;n++)for(let a=0;a<nodes[n].children.length;a++)for(let b=a+1;b<nodes[n].children.length;b++)for(const i of nodes[n].children[a])for(const j of nodes[n].children[b])p[Math.min(i,j)][Math.max(i,j)]=depths[n];return p.flatMap((r,i)=>r.slice(i+1));}
function opens(S){const T=tree(S),o=Array(9).fill(0);let k=0;for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){o[i]=Math.max(o[i],T[k]);o[j]=Math.max(o[j],T[k++]);}return o;}
function assignments(){const out=[];function perm(a,b=[]){if(!a.length){if(b[0]<b[1]&&b[1]<b[2]&&b[2]<b[3]&&b[0]<b[4])out.push(b);return;}for(let i=0;i<a.length;i++)perm(a.filter((_,j)=>j!==i),b.concat(a[i]));}perm([2,5,9,20,24]);return out;}
const choices=assignments();if(choices.length!==4)throw Error('assignments');
function layout(namespace,i){const r=tagged(namespace,'layout',namespace+i);let perm;do{perm=shuffle(lengths,r);}while(JSON.stringify(perm)===JSON.stringify(lengths));const other=choices.filter(x=>JSON.stringify(x)!==JSON.stringify([2,5,9,20,24]));return {perm,depths:other[r.below(other.length)]};}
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
function nullAudit(S,T,H,P,lens,expected){
 eq(T.map(s=>s.length),lens);eq(tree(T),expected);
 const OPEN=opens(S);
 for(let i=0;i<9;i++){
  eq(histogram(S[i]),histogram(T[i]));eq(S[i].slice(0,OPEN[i]+1),T[i].slice(0,OPEN[i]+1));
  if(T[i].some((a,t)=>t&&a===T[i][t-1]))throw Error('null double');
 }
 for(const h of H)for(let t=0;t<h.length;t++){
  eq(T[h.i][h.start+t],P[S[h.i][h.start+t]]);eq(T[h.j][h.other_start+t],P[S[h.j][h.other_start+t]]);
 }
}
function run(stage,n,namespace){
 const dst=path.join(GEN,stage+'.jsonl'),fd=fs.openSync(dst,'wx'),begin=Date.now();let rows=0;
 const full=fullFactory();for(let j=0;j<8;j++)eq(baseKey({m:16,level:3,c:.015673386,trial:namespace+j},j%2?30:27),full({m:16,level:3,c:.015673386,trial:namespace+j},j%2?30:27));
 for(let i=0;i<n;i++){
  const trial=namespace+i,L=layout(namespace,i);const base=baseKey({m:16,level:3,c:.015673386,trial},books[i%2].alphabet.length);
  for(const [cell,lens,depths] of [['baseline',lengths,[2,5,9,20,24]],['length',L.perm,[2,5,9,20,24]],['depth',lengths,L.depths],['both',L.perm,L.depths]]){
   const p=source(namespace,i,depths,lens),expected=targets(depths);
   for(const id of ['LF4','K0']){
    const key=E.key(id,base,trial),eng=E.engine(key),S=[];
    for(const pt of p.pt){const z=eng.codec(pt);eq(eng.codec(z.out,true).out,pt);eq(physical(key,pt),z.out);eq(physical(key,z.out,true),pt);S.push(z.out);}
    eq(tree(S),expected);if(S.some(s=>s.some((a,t)=>t&&a===s[t-1])))throw Error('double');
    const H=detector.detect(S).canonical,common={trial,index:i,cell,truth:id,namespace,language:p.language,book:p.book,lengths:lens,depths,draw:L};
    fs.writeSync(fd,JSON.stringify({...common,null:false,S,H,pt:p.pt,key,plans:p.plans,root_start:p.root_start,source_hash:sha(p.pt),key_hash:sha(key)})+'\n');rows++;
    const z=nuller.draw({S,H,trial,id,namespace,OPEN:opens(S)});nullAudit(S,z.S,H,z.null_receipt.P,lens,expected);
    fs.writeSync(fd,JSON.stringify({...common,null:true,S:z.S,parent_hash:sha(S),null_receipt:z.null_receipt})+'\n');rows++;
   }
  }
  process.stdout.write(JSON.stringify({stage,groups:i+1,n,rows,seconds:(Date.now()-begin)/1000})+'\n');
 }
 fs.closeSync(fd);return {stage,n,namespace,rows,seconds:(Date.now()-begin)/1000};
}
module.exports={source,physical,tree,nullAudit,targets,opens,assignments,layout,run,lengths};
if(require.main===module){const [stage,n,ns]=process.argv.slice(2);console.log(JSON.stringify(run(stage,+n,+ns)));}
