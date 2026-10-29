'use strict';
const fs=require('fs'),path=require('path'),E=require('./engine.cjs');const k=E.key(339000000,27),r=E.tagged(339000000,'witness'),A=27;
const a=Array.from({length:49},()=>r.below(A)), b=a.slice(); b[24]=(a[24]+1)%A;b[25]=(a[25]+1)%A;b[32]=(a[32]+2)%A;
let dl=k.deck.slice(),dr=dl.slice(),hl=[0,0,0],hr=[0,0,0],fl=-1,fr=-1, guardOn=0,guardOff=0,different=0,checks=0;const spare=Array.from({length:83},(_,i)=>i).find(i=>!k.read.includes(i));let outputs=[[],[]];
for(let t=0;t<49;t++){
 const ql=k.read[(hl.reduce((x,y)=>x+y,0)-a[t]+3*A)%A],qr=k.read[(hr.reduce((x,y)=>x+y,0)-b[t]+3*A)%A],vl=dl.indexOf(fl),vr=dl.indexOf(fr),delta=dr.map(f=>dl.indexOf(f));
 let l=ql===vl?spare:ql,j=delta[qr]===vr?delta[spare]:delta[qr], cl=ql===vl?dl[spare]:dl[ql],cr=dr[qr]===fr?dr[spare]:dr[qr];
 if((l===j)!==(cl===cr))throw Error('predicate');checks++;guardOn+=+(ql===vl||dr[qr]===fr);guardOff+=+(ql!==vl&&dr[qr]!==fr);different+=+(fl!==fr);outputs[0].push(cl);outputs[1].push(cr);
 dl=k.actions[a[t]].map(p=>dl[p]);dr=k.actions[b[t]].map(p=>dr[p]);fl=cl;fr=cr;hl.shift();hl.push(a[t]);hr.shift();hr.push(b[t]);
}
for(let i=0;i<2;i++){let src=i?b:a;if(JSON.stringify(E.run(k,src,4))!==JSON.stringify(outputs[i]))throw Error('engine mismatch');if(JSON.stringify(E.run(k,outputs[i],4,true))!==JSON.stringify(src))throw Error('inverse mismatch');}
const rho=[-1,0,1,1,0].map(x=>(x+A)%A); // adjacent same increments: -1, 0, 2, 2, 1; calculate directly below
const d=[1,1,0,0,0], influence=d.map((v,i)=>((-v+(d[i-1]||0)+(d[i-2]||0)+(d[i-3]||0))%A+A)%A);
if(!guardOn||!guardOff||!different||influence[1]!==0)throw Error('missing witness');
fs.writeFileSync(path.join(__dirname,'WITNESS.json'),JSON.stringify({checks,guardOn,guardOff,differentPrevious:different,adjacentInfluence:influence,bits:outputs[0].map((v,i)=>+(v===outputs[1][i])).join('')},null,2)+'\n');
function mutant(word,kind){let d=k.deck.slice(),h=[0,0,0],last=-1,out=[];for(const x of word){if(kind==='order')d=k.actions[x].map(p=>d[p]);let q=k.read[(h.reduce((u,v)=>u+v,0)-x+3*A)%A];let c=d[q]===last?d[spare]:d[q];out.push(c);if(kind!=='order')d=k.actions[x].map(p=>d[p]);last=c;if(kind==='history'){h.shift();h.push((x+1)%A);}else{h.shift();h.push(x);}}return out;}
for(const mode of ['order','history'])if(JSON.stringify(mutant(a,mode))===JSON.stringify(outputs[0]))throw Error('undetected '+mode);
