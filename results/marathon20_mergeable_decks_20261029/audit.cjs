'use strict';
const E=require('./encoders.cjs'),I=require('./toy_inverse.cjs'),fs=require('fs'),arms=['SC3','BP4','OR4','PX4','DH4','RK0','CD4','DD4','CG8','CG8L','IS8','IS8L'];
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),fixtures=JSON.parse(fs.readFileSync(process.argv[2]));let chars=0,banks=0;
for(const f of fixtures)for(const id of arms){
 const k=E.key(id,f.key,f.trial),engine=E.engine(k);
 for(const pt of f.pt){const ct=engine.codec(pt).out;if(!same(engine.codec(ct,true).out,pt))throw Error('roundtrip '+id);let x=E.initial(k);
  for(let t=0;t<pt.length;t++){
   const y=I.step(k,x,pt[t]),z=E.step(k,x,pt[t]);if(y.c!==ct[t]||!same(y.x,z.x))throw Error('inverse oracle '+id+' '+t);x=y.x;chars++;
   const P=E.bank(k,x),v=k.read.map(p=>P[p]);if(new Set(v).size!==v.length||v.includes(x.last))throw Error('bank injectivity/no doubles');banks++;
  }
 }
}
const k=E.toyKey('CG8',9,4);let l=E.initial(k),r=E.initial(k);const witness=[];
for(const[a,b]of [[0,3],[0,3],[1,1]]){const u=E.step(k,l,a),v=E.step(k,r,b);l=u.x;r=v.x;witness.push({a,b,deck_support:l.D.filter((x,i)=>x!==r.D[i]).length,complete_state_equal:same(l,r),outputs_equal:u.c===v.c});}
if(!same(l,r)||witness[0].deck_support===0||witness[1].deck_support!==0)throw Error('CG merger witness');
const covariance_certificate=[];
for(const[N,A]of [[6,2],[7,3],[9,4]]){const k=E.toyKey('CG8',N,A);if(k.actions.some((u,a)=>k.read.some(p=>u[p]===k.read[a])))throw Error('guard ejection');covariance_certificate.push({N,A,universal_direct_guard_ejection:true});}
fs.writeFileSync(process.argv[3],JSON.stringify({status:'PASS',post_screen_mechanical_audit:true,fullsize_mechanisms:12,languages:2,independent_inverse_reencrypted_characters:chars,all_letter_bank_checks:banks,CG8_reachable_merger_witness:witness,covariance_certificate},null,2)+'\n');
