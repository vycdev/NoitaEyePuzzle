'use strict';
const assert=require('assert'),fs=require('fs'),p=require('./physical.cjs');
const rail={kind:'RAIL',deck:[0,1,2,3,4],read:[0,2],d:3,S:[1,2,3,4,0],actions:[[0,1,2,3,4],[4,3,2,1,0]],guard:false};
let text=[0,1,0,1],expected=[0,1,4,0],out=p.encode(rail,text).out;assert.deepStrictEqual(out,expected);assert.deepStrictEqual(p.decode(rail,out),text);assert.notDeepStrictEqual(p.encode(rail,text,'commit').out,expected);
const even={...rail,deck:[0,1,2,3,4,5],read:[0,2],S:[1,2,3,4,5,0],actions:[[0,1,2,3,4,5],[5,4,3,2,1,0]]};
let evenOut=p.encode(even,text).out;assert.deepStrictEqual(evenOut,[0,5,2,1]);assert.deepStrictEqual(p.decode(even,evenOut),text);
const guard={kind:'K0',deck:[0,1,2,3,4],read:[0,1],d:0,S:[0,1,2,3,4],actions:[[0,1,2,3,4],[0,1,2,3,4]],guard:true,spare:2};
out=p.encode(guard,[0,0]).out;assert.deepStrictEqual(out,[0,2]);assert.deepStrictEqual(p.decode(guard,out),[0,0]);assert.notDeepStrictEqual(p.encode(guard,[0,0],'guard').out,out);
fs.writeFileSync(process.argv[2],JSON.stringify({status:'PASS',rail_expected:expected,even_rail_expected:evenOut,guard_expected:out,mutants:['wrong commit','disabled guard'],scope:'toy controls only'},null,2)+'\n');
