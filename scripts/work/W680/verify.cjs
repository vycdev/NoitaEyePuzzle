// Replay through the original 25 October modules. Inputs are resolved random
// choices, not precomputed shuffles of the working deck or primary counts.
'use strict';
const H = require('../../near_class_hybrid_20261025.cjs');
const R = require('../../related_text_models_20261025.cjs');
const {createHash} = require('node:crypto');
const {strict: assert} = require('node:assert');
const fs = require('node:fs');
const out = 'results/work/W680/';
const records = fs.readFileSync(out+'pairs.csv','utf8').trim().split('\n').slice(1);
const S = JSON.parse(fs.readFileSync(out+'sample.json'));
const id = R.ids(83);
const W = Array.from(id, () => new Uint8Array(83));
for (const q of [S.D,S.F]) {
  for (const x of id) {
    let y = x;
    for(let k=1;k<=3;k++) {
      y=q[y];
      W[y][x]++;
      W[x][y]++;
    }
  }
}

function count(lines) {
  // Traverse W2 first, so that no node above it can be credited.
  const root = new Map();
  let n=0, score=0;
  for(const m of [3,8,7,6,5,4,2,1,0]) {
    const line=lines[m];
    let node=root;
    for(let i=0;i<line.length;i++) {
      const x=line[i];
      if(!node.has(x)) {
        node.set(x,new Map());
        if (m!==3 && i!==0) {
          score+=W[line[i-1]][x]; n++;
        }
      }
      node=node.get(x);
    }
  }
  assert.equal(n,817);
  return score;
}

function fromChoices(fam,n,choices) {
  if (choices.actions) {
    return {read:R.ids(n).map(i=>i+1), actions:choices.actions, family:'full_xgak'};
  }
  // Factor the proposed permutations into descending Fisher-Yates draws.
  const tape=[];
  function fy(src,goal) {
    const a=src.slice();
    for(let p=src.length-1;p>=1;p--) {
      const j=a.indexOf(goal[p]);
      assert(j>=0 && j<=p);
      [a[j],a[p]]=[a[p],a[j]];
      tape.push([p+1,j]);
    }
    assert.deepEqual(a,goal);
  }
  const {sites,img,rest,swaps}=choices;
  fy(id,id);  // discarded random deck
  fy(id,sites);
  fy(R.ids(n),R.ids(n)); // all classes are 0
  fy(id.filter(x=>!sites.slice(0,n).includes(x)),img);
  fy(id.filter(x=>!img.slice(0,n).includes(x)),rest);
  for (const options of swaps) {
    tape.push([100,options.length?0:99]);
    for (const [x,y] of options) {
      fy(id,[x,y,...id.filter(t=>t!==x && t!==y)]);
    }
  }
  let ptr=0;
  const k=H.key(fam,n,{below(size) {
    const [bound,val]=tape[ptr++];
    assert.equal(bound,size);
    return val;
  }},{});
  assert.equal(ptr,tape.length);
  return k;
}

let done=0;
const input = require('node:readline').createInterface({input:process.stdin,crlfDelay:Infinity});
input.on('line',line=>{
  const [fam,lang,r,sd,sc,expected]=records[done].split(',');
  const {text,choices,control,index}=JSON.parse(line);
  assert.equal(index,done);
  assert.deepEqual(control.slice(74),S.deal);
  const k=fromChoices(fam,lang==='EN'?27:30,choices);
  const rows=k.actions || k.classes.map(c=>k.shuffles[c]);
  const sha=createHash('sha256');
  for(const field of [...text,k.read,...rows,control]) sha.update(Buffer.from(field));
  for (const [deck,score] of [[S.D,+sd],[control,+sc]]) {
    k.deck=deck;
    const wire=text.map(t=>H.encode(k,t));
    assert.deepEqual(wire.map(t=>H.decode(k,t)),text);
    assert.deepEqual(wire.map(t=>t.length),R.LENGTHS);
    assert.deepEqual(wire.flatMap((x,i)=>wire.slice(i+1).map(y=>R.lcp(x,y))),R.PREFIX);
    assert.equal(count(wire),score);
    for(const t of wire) sha.update(Buffer.from(t));
  }
  assert.equal(sha.digest('hex'),expected);
  done++;
});
input.on('close',()=> {
  assert.equal(done,8192);
  console.log('Replayed pairs',done);
});
