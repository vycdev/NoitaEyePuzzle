// Encoder correctness only: no detector, fingerprint, family scoring or Eyes.
'use strict';
const fs=require('fs'),path=require('path');
const P=require('./fingerprint_catalogue_20261029.cjs'),R=require('./related_text_models_20261025.cjs');
const OUT=path.join(R.ROOT,'results/fingerprint_catalogue_20261029'),GEN=path.join(OUT,'generated');
const protocol=JSON.parse(fs.readFileSync(path.join(OUT,'PROTOCOL.json'))),rows=[],p=P.source(0,0);
for(let cell of protocol.cells.filter(c=>c.kind!=='menu'&&c.dose===0)){
 const k=P.makeKey(cell,p.c.alphabet.length,0),S=p.pt.map(s=>P.contextCodec(k,s));
 S.forEach((s,i)=>R.eq(P.contextCodec(k,s,true),p.pt[i]));
 R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])));
 const file='ENCODER_'+cell.id+'_AUDIT.json';
 fs.writeFileSync(path.join(GEN,file),JSON.stringify({p,k,S,H:[]})+'\n',{flag:'wx'});
 rows.push({cell:cell.id,characters:1027,roundtrip:true,exact_opening_tree:true,no_adjacent_doubles:true,base_charts:k.charts.length,output_labels_used:new Set(S.flat()).size,file});
}
const output={status:'PASS',packets:rows.length,characters:1027*rows.length,rows,scope:'Post-pilot implementation correctness only. No fingerprint calculation, detector, statistic, threshold, family comparison, new power case, full study or Eye lookup. Every test uses the same known public source; not independent-book evidence.'};
fs.writeFileSync(path.join(OUT,'ENCODER_CONTROLS.json'),JSON.stringify(output,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify(output));
