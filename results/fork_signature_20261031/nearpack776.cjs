process.stderr.write('776_NEAR_PACK_ENTRY\n');process.on('uncaughtException',e=>{process.stderr.write(e.stack+'\n');process.exit(1)});
const fs=require('fs'),path=require('path'),ROOT=path.resolve(__dirname,'../..'),S={"L":[98,102,117,101,136,123,118,119,113],"OPEN":[24,24,24,5,9,5,20,20,20]};
const TREE=[[0,1,2],[3,4,5,6,7,8],[4,6,7,8],[6,7,8]],BLOCKS=[[0,1,2],[4,6,7,8]];
function fork(i,j){return Math.max(...[[[0,1,2,3,4,5,6,7,8],2],[[0,1,2],24],[[3,4,5,6,7,8],5],[[4,6,7,8],9],[[6,7,8],20]].filter(([g])=>g.includes(i)&&g.includes(j)).map(x=>x[1]));}
const PACKS=new Map();
function combinations(a,n){if(!n)return[[]];if(a.length<n)return[];return combinations(a.slice(1),n-1).map(v=>[a[0],...v]).concat(combinations(a.slice(1),n));}
function packs(dial){
 if(PACKS.has(dial.id))return PACKS.get(dial.id);
 let prototypes=dial.lengths.map((n,j)=>({kind:'quotation',length:n,segment:j,choices:j===0?[BLOCKS[0]]:combinations(BLOCKS[1],dial.copies[j])}));
 if(dial.shape==='OVERLAP')prototypes=[{kind:'quotation',length:dial.L+24,segment:0,overlap:[0,24],choices:[BLOCKS[0]]},{kind:'quotation',length:dial.L,segment:1,internal_lag:40,choices:[BLOCKS[1]]}];
 let profiles=[];function enumerate(j,qs){if(j<prototypes.length){let p=prototypes[j];for(let members of p.choices)enumerate(j+1,qs.concat([{...p,members:members.slice(),choices:undefined}]));return;}profiles.push(qs);}enumerate(0,[]);
 let feasible=[],capacities=[];
 for(let original of profiles){
  // Enumeration shares prefix objects; each realized profile owns its state.
  let specs=JSON.parse(JSON.stringify(original));
  let busy=S.L.map((n,i)=>Array.from({length:n},(_,t)=>t<=S.OPEN[i])),valid=true;
  for(let q of specs){q.starts=Array(q.members.length).fill(0);q.copies=[];if(q.internal_lag)q.internal_body=q.members.reduce((a,b)=>S.L[a]>S.L[b]?a:b);}
  for(let i=0;i<9;i++){
   let jobs=specs.filter(q=>q.members.includes(i)),total=jobs.reduce((a,q)=>a+q.length+(dial.shape==='NEAR_INDEL'?1:0)+(q.internal_body===i?q.internal_lag:0),0)+Math.max(0,jobs.length-1),slack=S.L[i]-S.OPEN[i]-1-total;
   if(slack<0){valid=false;break;}let at=S.OPEN[i]+1+slack;
   for(let q of jobs){q.starts[q.members.indexOf(i)]=at;let n=q.length+(dial.shape==='NEAR_INDEL'?1:0);busy[i].fill(true,at,at+n);if(q.internal_body===i){q.internal_start=at+q.internal_lag;busy[i].fill(true,q.internal_start,q.internal_start+n);at+=q.internal_lag;}at+=n+1;}
  }
  if(!valid)continue;
  for(const [members,lo,hi]of [[[0,1],24,49],[[6,8],20,42]])for(const i of members)busy[i].fill(true,lo,hi);
  let tiles=[],dp=[new Set([0])];
  for(let t=2;t<=56;t+=3){
   let candidates=[];
   for(let mask=1;mask<512;mask++){
    let members=[];for(let i=0;i<9;i++)if(mask>>i&1)members.push(i);
    // Short six-way tiles are legal: separators prevent a 24-letter class.
    // The <=5 condition is checked on final long-window components separately.
    if(members.length<2||!TREE.some(g=>members.every(i=>g.includes(i))))continue;
    if(!members.every(i=>t>=S.OPEN[i]+dial.h+1&&t+2<S.L[i]&&!busy[i].slice(t-1,t+3).some(Boolean)))continue;
    if(members.some(i=>members.some(j=>i<j&&t+1>fork(i,j)+32)))continue;
    candidates.push({mask,members,cost:members.length*(members.length-1)/2});
   }
   let options=new Map();function part(mask,cost,groups){if(mask===511){if(!options.has(cost))options.set(cost,groups);return;}let i=0;while(mask>>i&1)i++;part(mask|1<<i,cost,groups);for(let q of candidates)if(q.mask>>i&1&&!(q.mask&mask))part(mask|q.mask,cost+q.cost,groups.concat([q.members]));}part(0,0,[]);
   tiles.push({t,options});let nxt=new Set();for(let old of dp.at(-1))for(let c of options.keys())nxt.add(old+c);dp.push(nxt);
  }
  capacities.push({members:specs.map(q=>q.members),attainable:[...dp.at(-1)].map(x=>2*x).sort((a,b)=>a-b)});
  if(dp.at(-1).has(dial.B/2))feasible.push({specs,busy,tiles,dp});
 }
 let result={feasible,profiles:profiles.length,capacities};PACKS.set(dial.id,result);return result;
}

const dial=JSON.parse(fs.readFileSync(ROOT+'/results/near_copy_source_20261031/SETTINGS.json')).settings.find(x=>x.id==='WHOLE_L36_B210');const p=packs(dial);const x={status:p.feasible.length?'BUILT_CAPACITY':'NOT_BUILT',profiles:p.profiles,feasible_profiles:p.feasible.length,capacities:p.capacities,maximum_B:Math.max(...p.capacities.flatMap(x=>x.attainable)),requested_B:210,scope:'unchanged767 whole-quote profiles, right stacking and exact three-clock tile-grid DP, with the two requested pair windows reserved'};fs.writeFileSync(process.argv[2],JSON.stringify(x,null,2)+'\n');if(process.env.CPU776_PATH){let c=process.cpuUsage();fs.writeFileSync(process.env.CPU776_PATH,String((c.user+c.system)/1e6));}
