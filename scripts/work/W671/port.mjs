// Use the original Telescope port, pinned by SHA-256 before import.
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';
const file = 'generated/work_W671/nolla_prng.mjs';
if (createHash('sha256').update(readFileSync(file)).digest('hex') !==
    'b1ec3e634e8f8edbc77c6e026e2bc02ae93c268d20800a5afd4dc5dc96fc7cdb')
    throw Error('wrong NollaPrng');
const {NollaPrng} = await import(pathToFileURL(file));
if (process.argv[2] === 'deal') {
    const rng = new NollaPrng(0), inclusive = new NollaPrng(0);
    // Construction already advances. Set the state immediately before draw one.
    rng.Seed = inclusive.Seed = 234899046;
    const deck = Array.from({length:83}, (_,idx)=>idx), raw=[], swaps=[], floor=[];
    for (let n=deck.length; n>1; --n) {
        const j = Math.round(rng.Next() * (n-1));
        raw.push(rng.Seed);
        swaps.push(j);
        [deck[j],deck[n-1]]=[deck[n-1],deck[j]];
        floor.push(inclusive.Random(1,n)-1);
        if (rng.Seed !== inclusive.Seed) throw Error('stream mismatch');
    }
    const previous=[];
    for(let i=0;i<91;i++){rng.Prev();previous.push(rng.Seed);}
    const extracted=[];
    const csv=readFileSync('data/derived/trigrams.csv','utf8').trim().split(/\r?\n/);
    const messages=JSON.parse(readFileSync('data/derived/messages.json')).messages;
    for(let id=0;id<9;id++){
        const name=(id%2?'west':'east')+(1+(id>>1));
        const [u,l]=messages[name].rows;
        const digits=[u[0],u[1],l[0]].join('');
        const matches=csv.filter(s=>s.startsWith(name+',0,'));
        const value=parseInt(digits,5);
        if(matches.length!==1 || matches[0]!==[name,0,0,'up',digits,value].join(','))
            throw Error('bad extraction');
        extracted.push(value);
    }
    console.log(JSON.stringify({extracted,raw,swaps,deck,floor,previous}));
} else if(process.argv[2]==='coordinates') {
    const {worlds,positions} = JSON.parse(readFileSync(0,'utf8'));
    const buf=Buffer.alloc(worlds.length*positions.length*4);
    const r = new NollaPrng(0);
    let offset=0;
    for(const ws of worlds) for(const [x,y] of positions) {
        r.SetRandomSeed(ws,x,y);
        buf.writeUInt32LE(r.Seed,offset);
        offset+=4;
    }
    process.stdout.write(buf);
} else if(process.argv[2]==='triples') {
    const {triples} = JSON.parse(readFileSync(0,'utf8'));
    const buf=Buffer.alloc(triples.length*4);
    const r = new NollaPrng(0);
    triples.forEach(([w,x,y],k)=>{
        r.SetRandomSeed(w,x,y);
        buf.writeUInt32LE(r.Seed,4*k);
    });
    process.stdout.write(buf);
} else throw Error('specify deal, coordinates or triples');
