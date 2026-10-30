const fs=require('fs'),F=require('./graph546.cjs'),D=require('./detector.cjs'),M=require('./machines523.cjs');
function fixtureKey(sizes){let off=0;const voices=sizes.map(n=>{const g={n,offset:off,mul:F.ids(n).map(a=>F.ids(n).map(b=>(a+b)%n)),inv:F.ids(n).map(a=>(n-a)%n),readers:[0]};off+=n;return g;});return {id:'FIXTURE',A:sizes.length,N:83,voices,route:F.ids(sizes.length),read:sizes.map(()=>0),steps:sizes.map(()=>sizes.map(()=>1)),D:F.ids(83),initial:sizes.map(()=>0)};}
const S=[F.ids(36).map(i=>i%2),F.ids(36).map(i=>2+i%2)];const hand=D.detect(S).H;
const k=fixtureKey([41,42]),pt=[Array(126).fill(0),Array(126).fill(0)];k.route=[1,0];const starts=[[0,0],[0,1]],s=pt.map((p,i)=>M.codec(k,p,false,starts[i]).out),good=D.detect(s).H;
const ck=fixtureKey([24,24,35]),cp=[Array(72).fill(0),Array(72).fill(1)],cs=cp.map(p=>M.codec(ck,p).out),cross=D.detect(cs).H;
const out={hand:{H:hand,expected_ab:[4,4]},guaranteed:{H:good,expected_ab:[F.graph(good).a,F.graph(good).b]},cross:{H:cross,expected_ab:[F.graph(cross).a,F.graph(cross).b]}};
fs.writeFileSync(process.argv[2],JSON.stringify(out));
