/* Independent card-to-position replay of task-local synthetic certificates. */
const fs=require('fs'), path=require('path'), crypto=require('crypto'), assert=require('assert');
const root=__dirname;
const load=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(path.join(root,p))).digest('hex');
function legal(k){
  const n=k.n, sorted=x=>[...x].sort((a,b)=>a-b), sites=Array.from({length:n},(_,i)=>i);
  assert.deepStrictEqual(sorted(k.deck),sites);assert.deepStrictEqual(sorted(k.S),sites);
  assert.equal(new Set(k.read).size,k.a);assert.equal(k.F.length,Math.floor(n/2));
  assert(k.read.every(x=>k.F.includes(x)));
  for(let a=0;a<k.a;a++){
    const u=[...k.S];assert.equal(k.pairs[a].length,k.m);
    for(const [x,y] of k.pairs[a]){assert(x!==y&&x>=0&&x<n&&y>=0&&y<n);[u[x],u[y]]=[u[y],u[x]];}
    assert.deepStrictEqual(u,k.actions[a]);assert(!k.read.some(r=>u[r]===k.read[a]));
  }
}
function encode(k,text){
  legal(k);const inverses=k.actions.map(u=>{const v=Array(k.n);u.forEach((x,j)=>v[x]=j);return v;});
  return text.map(body=>{
    let positions=Array(k.n);k.deck.forEach((card,site)=>positions[card]=site);
    return body.map(a=>{const card=positions.indexOf(k.read[a]);assert(card>=0);positions=positions.map(site=>inverses[a][site]);return card;});
  });
}
let certificates=0, characters=0, residuals=0;
const certdir=path.join(root,'generated/certificates');
for(const name of fs.readdirSync(certdir).filter(x=>x.endsWith('.json'))){
  const c=JSON.parse(fs.readFileSync(path.join(certdir,name),'utf8'));
  assert.deepStrictEqual(encode(c.planted.key,c.planted.plaintext),c.ciphertext);
  assert.deepStrictEqual(encode(c.returned.key,c.returned.plaintext),c.ciphertext);
  const changes=[];
  c.planted.plaintext.forEach((body,b)=>body.forEach((x,t)=>{if(x!==c.returned.plaintext[b][t])changes.push([b,t]);}));
  assert.deepStrictEqual(changes,c.residual);certificates++;residuals+=changes.length;
  characters+=2*c.ciphertext.reduce((s,b)=>s+b.length,0);
}
const freeze=load('FREEZE.json');for(const [p,h] of Object.entries(freeze.files))assert.equal(sha(p),h,p);
for(const stage of ['PILOT','DEVELOPMENT','RUNG']){
  const fn=path.join(root,stage+'_OUTPUT_SEAL.json');if(!fs.existsSync(fn))continue;
  for(const [p,h] of Object.entries(load(stage+'_OUTPUT_SEAL.json').files))assert.equal(sha(p),h,p);
}
const receipt={status:'PASS',certificates,independent_physical_characters:characters,residual_positions:residuals,
  frozen_hashes_preserved:true,output_seals_preserved:true,method:'Independent JavaScript inverse position update, every recorded selected/planted witness and changed coordinate.'};
fs.writeFileSync(path.join(root,'INDEPENDENT_REPLAY.json'),JSON.stringify(receipt,null,2)+'\n');
console.log(JSON.stringify(receipt));
