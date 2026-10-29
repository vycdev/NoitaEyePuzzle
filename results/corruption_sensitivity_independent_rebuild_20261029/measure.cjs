'use strict';
// Independent serial aligned-start scan and graph walk for the frozen 302 protocol.
const fs=require('fs');
const HIST=new Set(['6,7,67,70,34','7,8,33,32,33','7,8,67,65,33','1,2,28,33,28','6,8,67,68,30']);
function prefix(a,b){let x=0;while(x<a.length&&x<b.length&&a[x]===b[x])x++;return x}
function catalog(S){
 const cut=S.map((a,i)=>Math.max(0,...S.slice(0,i).map(b=>prefix(a,b)))), H=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++){
  const A=S[i],B=S[j];
  for(let off=1-A.length;off<B.length;off++){
   const first=Math.max(cut[i],cut[j]-off,0,-off), last=Math.min(A.length,B.length-off);
   for(let l=first;l+24<=last;l++){
    const forward=new Int16Array(83).fill(-1), reverse=new Int16Array(83).fill(-1);let r=l, kinds=0, eq=0;
    while(r<last){let x=A[r],y=B[r+off];if((forward[x]>=0&&forward[x]!==y)||(reverse[y]>=0&&reverse[y]!==x))break;
     if(forward[x]<0){forward[x]=y;reverse[y]=x;kinds++} eq+=x===y;r++;
    }
    if(r-l<24 || (r-l)*1<4*eq || r-l-kinds<3)continue;
    if(l>first){let x=A[l-1],y=B[l-1+off];if((forward[x]<0||forward[x]===y)&&(reverse[y]<0||reverse[y]===x))continue}
    let arrows=[];for(let a=0;a<83;a++)if(forward[a]>=0)arrows.push([a,forward[a]]);
    H.push({i,j,start:l,end:r,other_start:l+off,other_end:r+off,offset:off,length:r-l,strength:r-l-kinds,distinct:kinds,literal_equalities:eq,arrows});
   }
  }
 }
 return {cuts:cut,H};
}
function hist(h){return HIST.has([h.i,h.j,h.start,h.other_start,h.length].join(','))}
function graph(S,H){
 let maps=H.map(h=>new Map(h.arrows)), nc=0,ncc=[];
 for(let a=0;a<H.length;a++)for(let b=0;b<a;b++){
  if(hist(H[a])&&hist(H[b]))continue;
  let f=maps[a],g=maps[b];for(let x of f.keys())if(g.has(x)&&f.has(g.get(x))&&g.has(f.get(x))&&f.get(g.get(x))!==g.get(f.get(x))){nc++;if(ncc.length<119)ncc.push([a,b,x])}
 }
 const adj=Array.from({length:S.length},()=>[]), offsets=new Map();
 H.forEach((h,k)=>{
  let key=h.i+','+h.j;if(!offsets.has(key))offsets.set(key,new Set());offsets.get(key).add(h.offset);
  adj[h.i].push({a:h.i,b:h.j,lo:h.start,hi:h.end,d:h.offset,m:maps[k],id:2*k});
  adj[h.j].push({a:h.j,b:h.i,lo:h.other_start,hi:h.other_end,d:-h.offset,m:new Map(h.arrows.map(([x,y])=>[y,x])),id:2*k+1});
 });
 let best=0,bad=0,triangle=null;
 for(let a=0;a<S.length;a++)for(const e of adj[a])for(const f of adj[e.b])if(f.b!==a)for(const g of adj[f.b])if(g.b===a&&e.d+f.d+g.d===0){
  let lo=Math.max(e.lo,f.lo-e.d,g.lo-e.d-f.d),hi=Math.min(e.hi,f.hi-e.d,g.hi-e.d-f.d);if(lo>=hi)continue;
  let good=0,fail=0;for(const x of new Set(S[a].slice(lo,hi))){const y=g.m.get(f.m.get(e.m.get(x)));if(y===x)good++;else fail++}
  bad+=fail;if(!fail&&good>best){best=good;triangle=[e.id,f.id,g.id]}
 }
 let nodes=0,cycles=[],capped=false;
 function dfs(root,at,seen,d,lo,hi,first,last,path){
  if(++nodes>20000000){capped=true;return}
  for(const e of adj[at]){
   if(e.id===(last^1))continue;
   const l=Math.max(lo,e.lo-d),u=Math.min(hi,e.hi-d);if(l>=u)continue;
   if(e.b===root){if(path.length+1<=8&&d+e.d===0&&first<(e.id^1)){cycles.push([...path,e.id]);if(cycles.length===69)return}}
   else if(path.length+1<8&&e.b>root&&!seen.has(e.b)){seen.add(e.b);dfs(root,e.b,seen,d+e.d,l,u,first,e.id,[...path,e.id]);seen.delete(e.b)}
   if(capped||cycles.length>=69)return;
  }
 }
 for(let root=0;root<S.length&&!capped&&cycles.length<69;root++)for(const e of adj[root])if(e.b>root){dfs(root,e.b,new Set([root,e.b]),e.d,e.lo,e.hi,e.id,e.id,[e.id]);if(capped||cycles.length>=69)break}
 const status=capped?'UNKNOWN':cycles.length===69?'AT_LEAST':'EXACT';
 const values={passages:H.length,extras:H.filter(h=>!hist(h)).length,max_offsets:Math.max(0,...Array.from(offsets.values(),x=>x.size)),closures:status==='UNKNOWN'?null:cycles.length,closure_status:status,noncommuting:nc,triangle_agreements:best,triangle_failures:bad};
 const hits={passages:values.passages>=18,extras:values.extras>=13,max_offsets:values.max_offsets>=4,closures:status!=='UNKNOWN'&&values.closures>=69,noncommuting:nc>=119,triangle_agreements:best>=25&&bad===0};
 return {score:{...values,hits,joint:Object.values(hits).every(Boolean)},cert:{cycles,noncommuting:ncc,triangle,nodes}};
}
if(require.main===module) for(const line of fs.readFileSync(process.argv[2],'utf8').trim().split('\n')){
 if(!line)continue;const q=JSON.parse(line), det=catalog(q.S), g=graph(q.S,det.H);fs.appendFileSync(process.argv[3],JSON.stringify({trial:q.trial,quota:q.quota,...det,...g})+'\n');
}

module.exports={catalog,graph};
