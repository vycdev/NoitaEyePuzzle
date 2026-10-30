'use strict';
const fs=require('fs'),Module=require('module'),path=require('path');
const D=__dirname, src=fs.readFileSync(D+'/original_machines717.cjs','utf8');
// The historical copy is unchanged. Only counters and exit diagnostics are inserted.
function instrument(s){
 s=s.replace('let rejected=0,best=',"const audit={attempts:0,accepted:0,first_reject:{bad:0,noDouble:0,cover1:0,orbit:0,gapWitness:0},overlap:{noDouble:0,cover1:0,orbit:0,gapWitness:0},reader_images_changed:0,reader_maps_before_free_valid:0};let rejected=0,best=");
 s=s.replace('let S=core.S.slice(),Ts=[]','audit.attempts++;let S=core.S.slice(),Ts=[]');
 s=s.replace('if(bad||m<A-1){rejected++;continue;}', 'if(bad||m<A-1){audit.first_reject.bad++;rejected++;continue;}');
 s=s.replace('Ts.forEach((T,a)=>{while', 'const before=Ts.map(T=>read.map(x=>T[x])); if(read.every((x,j)=>new Set(Ts.map(T=>S[T[x]])).size===A))audit.reader_maps_before_free_valid++;Ts.forEach((T,a)=>{while');
 s=s.replace("shape==='COVERL'?frontier:null);});", "shape==='COVERL'?frontier:null);});if(Ts.some((T,a)=>read.some((x,j)=>T[x]!==before[a][j])))audit.reader_images_changed++;");
 s=s.replace('if(!noDouble(k)||!cover1(k)||orbit(actions,n)!==n){rejected++;continue;}', "const nd=noDouble(k),cv=cover1(k),or=orbit(actions,n)===n,gw=shape!=='TOWER'||!!gapWitness(k,2);for(const [f,v]of Object.entries({noDouble:nd,cover1:cv,orbit:or,gapWitness:gw}))if(!v)audit.overlap[f]++;if(!nd||!cv||!or){audit.first_reject[!nd?'noDouble':!cv?'cover1':'orbit']++;rejected++;continue;}");
 s=s.replace("if(shape==='TOWER'&&!gapWitness(k,2)){rejected++;continue;}","if(shape==='TOWER'&&!gapWitness(k,2)){audit.first_reject.gapWitness++;rejected++;continue;}");
 s=s.replace("if(!best)throw Error('constructive key cap '+shape+' '+A+' '+m+' '+trial);", "audit.accepted=valid;if(!best)return {failed:true,audit};best.audit=audit;");
 return s;
}
function compile(s,n){let m=new Module(D+'/'+n,module);m.filename=D+'/'+n;m.paths=module.paths;m._compile(s,m.filename);return m.exports;}
const M=compile(instrument(src),'instrumented_original.cjs'),C=require('./reused705/coded705.cjs');
const menu=JSON.parse(fs.readFileSync(D+'/original_MENU.json')),seeds=[717020000,...Array.from({length:16},(_,j)=>726000000+j)];
const out=[];for(const trial of seeds){let b=C.B.base(trial,'constructor_audit').base;
 for(const id of menu.arms){const q=menu.spec[id],t=performance.now(),k=M.key(q.shape,q.A,q.m,{...b.key,read:b.key.read.slice(0,5)},trial),seconds=(performance.now()-t)/1000;
 out.push({id,trial,failed:!!k.failed,seconds,audit:k.audit,core:{read:b.key.read.slice(0,5),S_read:b.key.read.slice(0,5).map(x=>b.key.S[x]),regionF_read:b.key.read.slice(0,5).map(x=>b.key.regionF.includes(x))}});
 process.stderr.write(JSON.stringify(out.at(-1))+'\n');
 }}
fs.writeFileSync(D+'/CONSTRUCTOR_ORIGINAL_AUDIT.json',JSON.stringify({instrumentation:'Only counters, deterministic diagnostics and failure return added; RNG, candidate creation, validation, ranking and cap unchanged.',rows:out},null,2)+'\n');
fs.writeFileSync(D+'/generated/instrumented_original.cjs',instrument(src));
