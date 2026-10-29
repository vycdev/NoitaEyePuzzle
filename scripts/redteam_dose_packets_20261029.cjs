// Supplied public synthetic encoders only. The independent Python detector is used downstream.
'use strict';const fs=require('fs'),path=require('path');
const P=require('./fingerprint_catalogue_20261029.cjs'),F=require('./family_discrimination_20261027.cjs');
const root=path.resolve(__dirname,'..'),out=path.join(process.env.NOITA_REDTEAM_OUT||path.join(root,'results/red_team_replication_20261029'),'generated');
const cells=JSON.parse(fs.readFileSync(path.join(root,'results/fingerprint_catalogue_20261029/PROTOCOL.json'))).cells;
const fd=fs.openSync(path.join(out,'DOSE_PACKETS.jsonl'),'w');
for(const law of ['pure_rotation','cycle83_anchor_site'])for(let dose=0;dose<=2;dose++)for(let trial=0;trial<16;trial++){
 const cell=cells.find(c=>c.law===law&&c.dose===dose),p=P.source(trial,dose),k=P.makeKey(cell,p.c.alphabet.length,trial);
 const S=p.pt.map(s=>F.encode(k,s));S.forEach((s,i)=>{if(JSON.stringify(F.decode(k,s))!==JSON.stringify(p.pt[i]))throw Error('physical codec roundtrip');});
 fs.writeSync(fd,JSON.stringify({cell:cell.id,law,dose,trial,S})+'\n');
}fs.closeSync(fd);
