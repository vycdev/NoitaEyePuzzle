'use strict';
// Independent enumeration and pairwise equality test; reads predictions only after seal.
const fs=require('fs'),crypto=require('crypto'),path=require('path'), C=require('./census.cjs');
const physical=require('./physical.cjs');
const H=__dirname,G=path.join(H,'generated'),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),assert=(x,s)=>{if(!x)throw Error(s)},hash=b=>crypto.createHash('sha256').update(b).digest('hex');
function enum2(pt){let cuts=pt.map((v,i)=>{let max=0;pt.forEach((w,j)=>{if(i===j)return;let q=0;while(q<v.length&&q<w.length&&v[q]===w[q])q++;max=Math.max(max,q);});return max;}),rows=[];
 for(let i=0;i<pt.length;i++)for(let j=i+1;j<pt.length;j++)for(let x=cuts[i];x<pt[i].length;x++)for(let y=cuts[j];y<pt[j].length;y++){
  if(pt[i][x]!==pt[j][y]||(x>cuts[i]&&y>cuts[j]&&pt[i][x-1]===pt[j][y-1]))continue;
  let n=0;while(x+n<pt[i].length&&y+n<pt[j].length&&pt[i][x+n]===pt[j][y+n])n++;if(n>=24)rows.push([i,j,x,y,n]);
 }return rows.sort((a,b)=>a.join(',').localeCompare(b.join(',')));}
function kernel(a,b){for(let i=0;i<a.length;i++)for(let j=0;j<i;j++)if((a[i]===a[j])!==(b[i]===b[j]))return [i,j];return [a.length,null];}
function sum(rows){let groups={};for(const r of rows){let k=r.id+'/'+r.language;let g=groups[k]??={packets:new Set(),runs:0,whole:0,orig_bank:0,new_suffix:0,context_without_bank:0,omission:0,visited_only:0,offsets:{},lengths:{},witness:{}};g.packets.add(r.trial);g.runs++;g.whole+=r.first_arrow_failure===r.run[4];g.orig_bank+=r.original_map_bank_survives;g.new_suffix+=r.new_map_bank_suffix!==null;g.context_without_bank+=r.context_without_bank;g.omission+=r.omission_obstruction;g.visited_only+=r.visited_only;g.offsets[r.offset]=(g.offsets[r.offset]||0)+1;g.lengths[r.run[4]]=(g.lengths[r.run[4]]||0)+1;for(const [label,val] of Object.entries({preserving:r.original_map_bank_survives,breaking:!r.original_map_bank_survives,context_without_bank:r.context_without_bank,omission:r.omission_obstruction,visited_only:r.visited_only,arrow_failure:r.first_arrow_failure<r.run[4],no_suffix:r.new_map_bank_suffix===null}))if(val&&!g.witness[label])g.witness[label]={trial:r.trial,run:r.run,first_arrow_failure:r.first_arrow_failure,arrow_witness:r.arrow_witness,first_bank_failure:r.first_bank_failure};}
 for(const g of Object.values(groups))g.packets=g.packets.size;return groups;}
function run(pilot=false){let ps=C.get(), rows=[];if(pilot)ps=ps.filter(p=>ps.filter(q=>q.id===p.id&&q.language===p.language).indexOf(p)<0); // replaced below
 if(pilot){let all=C.get();ps=[];for(let id of ['S01','S02','CH8','CH9'])for(let lang of ['en','fi'])ps.push(...all.filter(p=>p.id===id&&p.language===lang).slice(0,2)); for(const p of ps)rows.push(...require('./pilot_prediction.cjs')(p));}
 else {let seal=JSON.parse(fs.readFileSync(path.join(H,'PREDICTION_SEAL.json'))),data=fs.readFileSync(path.join(G,'predictions.jsonl'));assert(hash(data)===seal.sha256,'seal mismatch');rows=data.toString().trim().split('\n').filter(Boolean).map(JSON.parse);}
 let checked=0, bankTicks=0, char=0;
 for(const p of ps){let {k,pt,tr}=C.reconstructed(p),rr=rows.filter(r=>r.id===p.id&&r.trial===p.trial&&r.language===p.language),expected=enum2(pt),actual=rr.map(r=>r.run).sort((a,b)=>a.join(',').localeCompare(b.join(',')));assert(eq(expected,actual),'independent enumeration '+p.id+' '+p.trial);for(let j=0;j<pt.length;j++){assert(eq(physical(k,p.S[j],true),pt[j]),'independent physical decode');assert(eq(physical(k,pt[j],false),p.S[j]),'independent physical encode');}char+=pt.reduce((n,x)=>n+x.length,0);
 for(const r of rr){let [i,j,x,y,n]=r.run,A=p.S[i].slice(x,x+n),B=p.S[j].slice(y,y+n),failure=kernel(A,B);assert(failure[0]===r.first_arrow_failure&&eq(failure[1],r.arrow_witness?.[1]??null),'kernel '+p.trial);
 let inv=[];k.L.forEach((x,i)=>inv[x]=i);let mod=x=>(x%83+83)%83;
 function cov(t,d){let m=v=>v<0?-1:k.L[mod(inv[v]+d)];return tr[i][x+t].bank.every((v,jj)=>m(v)===tr[j][y+t].bank[jj]);}
 let delta=mod(tr[j][y].z-tr[i][x].z);assert(delta===r.entry_delta,'phase');let good=[];for(let t=0;t<n;t++){let z=C.audit(k,tr[i][x+t],tr[j][y+t]);let c=r.checks[t];assert(z.delta===c.delta&&z.raw===c.raw&&z.omit===c.omit&&z.bank===c.bank&&z.context===c.context,'bank tick');assert(cov(t,delta)===c.fixedBank,'fixed bank');good.push(cov(t,delta));bankTicks++;}
 assert(good.every(Boolean)===r.original_map_bank_survives,'original bank');let suffix=null;for(let t=0;t<n;t++){let d=mod(tr[j][y+t].z-tr[i][x+t].z),works=true;for(let u=t;u<n;u++)if(!cov(u,d)){works=false;break;}if(works){suffix=t;break;}}assert(suffix===r.new_map_bank_suffix,'suffix');checked++;
 }}
 let result={status:'PASS',packets:ps.length,characters:char,runs:checked,bank_ticks:bankTicks,prediction_errors:0,groups:sum(rows)};return result;}
if(require.main===module){const mode=process.argv[2];let result=run(mode==='pilot');fs.writeFileSync(path.join(H,mode==='pilot'?'PILOT_VALIDATION.json':'VALIDATION.json'),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify({status:result.status,packets:result.packets,runs:result.runs,bank_ticks:result.bank_ticks}));}
module.exports={run,sum,enum2,kernel};
