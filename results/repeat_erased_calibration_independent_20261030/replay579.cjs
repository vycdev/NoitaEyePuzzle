'use strict';
const fs=require('fs'),readline=require('readline'),D=require('./detector579.cjs'),path=require('path'),R=require(path.resolve(__dirname,'generated/mirror/scripts/related_text_models_20261025.cjs'));
function check(p){let k=p.key;if(new Set(k.deck).size!==83)throw Error('deck');for(let a=0;a<k.read.length;a++){if(new Set(k.actions[a]).size!==83||k.read.some(x=>k.actions[a][x]===k.read[a]))throw Error('action');}
 for(let b=0;b<p.pt.length;b++){let deck=k.deck.slice();for(let t=0;t<p.pt[b].length;t++){let a=p.pt[b][t],c=p.S[b][t];if(deck[k.read[a]]!==c||k.read.indexOf(deck.indexOf(c))!==a||t&&p.S[b][t-1]===c)throw Error('physical');let next=Array(83);for(let i=0;i<83;i++)next[i]=deck[k.actions[a][i]];deck=next;}}
 for(const q of [p.pt,p.S]){let tree=q.flatMap((v,i)=>q.slice(i+1).map(w=>{let t=0;while(t<v.length&&t<w.length&&v[t]===w[t])t++;return t}));if(JSON.stringify(tree)!==JSON.stringify(R.PREFIX))throw Error('tree')}
 if(JSON.stringify(D.detect(p.S).H)!==JSON.stringify(p.H))throw Error('detector');}
if(require.main===module)(async()=>{let n=0;for await(let line of readline.createInterface({input:fs.createReadStream(process.argv[2]),crlfDelay:Infinity})){if(line){check(JSON.parse(line));n++}}console.log(JSON.stringify({packets:n,status:'PASS'}));})().catch(e=>{console.error(e);process.exit(1)});
module.exports={check};
