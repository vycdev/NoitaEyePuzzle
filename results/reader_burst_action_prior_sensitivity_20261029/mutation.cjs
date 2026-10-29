'use strict';
const assert=require('assert'),fs=require('fs'),crypto=require('crypto'),{group}=require('./export.cjs'),{factory}=require('./factory.cjs'),{inspect}=require('./validate.cjs');
const g=group(352000000,0),clone=x=>JSON.parse(JSON.stringify(x)),fails=[];
function mustFail(name,f){try{f();throw Error('undetected '+name);}catch(e){if(e.message==='undetected '+name)throw e;fails.push(name);}}
function replay(x){assert.deepStrictEqual(x,group(x.ns,x.rep));}
let x=clone(g);x.ns++;mustFail('wrong full seed',()=>replay(x));
x=clone(g);[x.rows[0].prior,x.rows[1].prior]=[x.rows[1].prior,x.rows[0].prior];mustFail('swapped labels',()=>replay(x));
x=clone(g);x.rows.pop();mustFail('missing row',()=>replay(x));
x=clone(g);x.rows[1]=clone(x.rows[0]);mustFail('duplicate row',()=>replay(x));
x=clone(g);x.rows[0].x[30]=(x.rows[0].x[30]+1)%83;x.digest=crypto.createHash('sha256').update(JSON.stringify(x.rows)).digest('hex');mustFail('valid-hash semantic corruption',()=>{delete x.digest;replay(x);});
let k=factory(g.ns,27), row=g.rows.find(r=>r.cell==='k2'&&r.reader==='LF4'&&r.prior==='wrong'),b=g.cells.find(c=>c.name==='k2').b;
let broken=clone(k.wrong);broken.actions[g.a[0]][0]=(broken.actions[g.a[0]][0]+1)%83;
mustFail('altered action recipe',()=>assert.deepStrictEqual(broken.actions,k.wrong.actions));
mustFail('wrong reader',()=>inspect(k.wrong,g.a,row.x,3));
mustFail('wrong update',()=>{let bad=clone(k.wrong);bad.actions=bad.actions.map((a,i)=>k.core.actions[i]);inspect(bad,g.a,row.x,4);});
mustFail('guard fault',()=>{let bad=clone(row.x);bad[1]=(bad[1]+1)%83;inspect(k.wrong,g.a,bad,4);});
console.log(JSON.stringify({detected:fails},null,2));
