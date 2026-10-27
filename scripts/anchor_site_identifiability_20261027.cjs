'use strict';
const fs=require('fs'),mod=x=>((x%83)+83)%83;
function identify(p){
 const begin=Date.now(),A=p.alphabet.length,truth=p.plaintext.flat(),ct=p.ciphertext,k=p.key;
 const bank=new Int16Array(83),inv=new Int16Array(83),d=new Int16Array(83);
 function decode(q,phi){bank.fill(-1);q.read.forEach((r,a)=>bank[r]=a);let out=[];
  for(let row of ct){for(let c=0;c<83;c++){inv[c]=phi[c];d[phi[c]]=c;}
   for(let t=0;t<row.length;t++){let c=row[t],x=inv[c],r=mod(x+t),a=bank[r];if(a<0)return null;out.push(a);
    let z=mod(q.dest[a]-t-1),other=d[z];[d[x],d[z]]=[d[z],d[x]];inv[c]=z;inv[other]=x;}}
  return out;
 }
 const legalz=(q,a,z)=>!q.read.includes(z)&&z!==mod(q.read[a]+1);
 const legalr=(q,a,r)=>q.read.every((v,b)=>a===b||(v!==r&&v!==mod(r+1)&&v!==mod(r-1)))&&!q.dest.includes(r)&&q.dest[a]!==mod(r+1);
 let trials=0,valid=0,same=0,different=0,nonglobal=0,min=1e9,max=0,maxnon=0,witness=null,types={};
 function test(q,phi,type){trials++;let text=decode(q,phi);if(!text)return;valid++;types[type]=(types[type]||0)+1;
  let diff=0,global=true,map=new Int16Array(A).fill(-1),back=new Int16Array(A).fill(-1);
  for(let i=0;i<truth.length;i++){let a=truth[i],b=text[i];diff+=a!==b;if((map[a]>=0&&map[a]!==b)||(back[b]>=0&&back[b]!==a))global=false;map[a]=b;back[b]=a;}
  if(!diff){same++;return;}different++;min=Math.min(min,diff);max=Math.max(max,diff);
  if(!global){nonglobal++;if(diff>maxnon){maxnon=diff;let off=phi[0];witness={type,read:q.read.map(x=>mod(x-off)),dest:q.dest.map(x=>mod(x-off)),phi:phi.map(x=>mod(x-off))};}}
 }
 if(JSON.stringify(decode(k,k.phi))!==JSON.stringify(truth))throw Error('true-key decode');
 for(let a=0;a<A;a++)for(let z=0;z<83;z++)if(z!==k.dest[a]&&legalz(k,a,z)){let q={read:k.read,dest:k.dest.slice()};q.dest[a]=z;test(q,k.phi,'destination_move');}
 for(let a=0;a<A;a++)for(let r=0;r<83;r++)if(r!==k.read[a]&&legalr(k,a,r)){let q={read:k.read.slice(),dest:k.dest};q.read[a]=r;test(q,k.phi,'read_move');}
 for(let a=0;a<A;a++)for(let b=0;b<a;b++){let q={read:k.read,dest:k.dest.slice()};[q.dest[a],q.dest[b]]=[q.dest[b],q.dest[a]];if(q.dest[a]!==k.dest[a]&&legalz(q,a,q.dest[a])&&legalz(q,b,q.dest[b]))test(q,k.phi,'destination_exchange');}
 for(let a=0;a<83;a++)for(let b=0;b<a;b++){let phi=k.phi.slice();[phi[a],phi[b]]=[phi[b],phi[a]];test(k,phi,'deck_transposition');}
 let renamed={read:new Array(A),dest:new Array(A)};for(let a=0;a<A;a++){renamed.read[(a+1)%A]=k.read[a];renamed.dest[(a+1)%A]=k.dest[a];}
 let txt=decode(renamed,k.phi);if(!txt||txt.some((a,i)=>a===truth[i]))throw Error('renaming witness');
 return {id:p.id,language:p.language,true_key_exact:true,seconds:(Date.now()-begin)/1000,trials,valid,same_plaintext:same,different_plaintext:different,nonglobal_renaming:nonglobal,min_changed:different?min:0,max_changed:max,max_nonglobal_changed:maxnon,cyclic_rename_changed:truth.length,valid_by_type:types,witness};
}
module.exports={identify};
if(require.main===module){let plants=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),rows=plants.map(identify);fs.writeFileSync(process.argv[3],JSON.stringify({rows})+'\n',{flag:'wx'});}
