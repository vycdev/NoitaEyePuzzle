process.stderr.write('776_NODE_ENTRY\n');
process.on('uncaughtException',e=>{process.stderr.write(e.stack+'\n');process.exit(1)});
'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),Q=ROOT+'/results/whole_window_source_20261031/generated/pinned745',V=Q+'/generated/closure/vendor',O=V+'/results/marathon31_delayed_commit_20261030';
const TC=require(O+'/tc109.cjs'),Core=require(O+'/core.cjs'),K=require(V+'/results/lf4_k0_fresh_replication_20261030/encoders.cjs'),Base=require(Q+'/machine740.cjs'),F=require(Q+'/generated/closure/constructions599.cjs'),M=require(Q+'/generated/closure/machines599.cjs');
const Low=require(ROOT+'/results/flat_arm_redteam_20261030/factory751.cjs');
function beat(){if(process.env.CPU776_PATH){let c=process.cpuUsage();fs.writeFileSync(process.env.CPU776_PATH,String((c.user+c.system)/1e6));}}
function rail(id,core,A,t){const[,dose,delay]=id.split('_'),k=F.make('SND',+delay,A,t,83,core.deck.slice());let orders=k.tapes.map((ps,a)=>{let cut=20,x=F.shuffle(ps.slice(0,cut),Base.rng('rail-order',t,a,0)),y=F.shuffle(ps.slice(cut),Base.rng('rail-order',t,a,1)),out=[],nx=0,ny=0;for(let j=1;j<=41;j++)out.push(Math.round(cut*j/41)>Math.round(cut*(j-1)/41)?x[nx++]:y[ny++]);return out;});k.tapes=orders.map(ps=>ps.slice(0,+dose));k.actions=k.tapes.map(ps=>{let z=F.ids(83);for(const[x,y]of ps)[z[x],z[y]]=[z[y],z[x]];return z.map(p=>k.S[p]);});return{...k,id};}
function make(id,A,lang,t){let core=Core.key('RA12',TC.makeKey({m:16,level:3,c:.015673386,trial:t},A),t);
 if(id==='K0_LOW')return Low.low(A,lang,t);
 if(id==='K0'||id==='R_6_3')return Base.key(id,core,A,t);
 if(id.startsWith('R_'))return rail(id,core,A,t);
 if(id==='LF4_TC6'||id==='QT_TC6_3'){let z=K.key('TC6',core,t),kind=id==='LF4_TC6'?'LF4':'QT';return{...z,id,kind,d:kind==='QT'?3:0,guard:true,spare:F.ids(83).find(p=>!z.read.includes(p))};}
 if(id==='TWIN41')return Base.key('R_6_3',core,A,t); // Python exact764 adapter supplies odd-orbit actions.
 throw Error('machine');}
const[mode,src,dst]=process.argv.slice(2);
if(mode==='books'){const B=require(V+'/scripts/repetition_structure_20261029.cjs');fs.writeFileSync(dst,JSON.stringify(B.load().map(b=>({book:b.book,language:b.language,alphabet:b.alphabet,text:b.text}))));beat();}
else if(mode==='keys'){let q=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');for(let i=0;i<q.n;i++){let lang=Math.floor(i/2)%2===0?'en':'fi',book=(lang==='en'?0:3)+(Math.floor(i/4)%(lang==='en'?3:6)),A=lang==='en'?27:30,t=q.base+i*9+book;let key=make(q.machine,A,lang,t);fs.writeSync(fd,JSON.stringify({index:i,trial:t,language:lang,book_index:book,key})+'\n');if(i%16===0)beat();}fs.closeSync(fd);beat();}
else if(mode==='reference'){let jobs=JSON.parse(fs.readFileSync(src));fs.writeFileSync(dst,JSON.stringify(jobs.map(q=>q.pts?q.pts.map(pt=>M.codec(q.key,pt).out):M.codec(q.key,q.pt).out)));beat();}
else throw Error('mode');
fs.writeFileSync(dst+'.pins.json',JSON.stringify(Object.keys(require.cache).map(p=>({path:p,sha256:crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')})),null,2)+'\n');
