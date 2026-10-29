// AFTER independent Stage1/2 outputs were sealed: reuse only published synthetic encoders.
'use strict';
const fs=require('fs'),path=require('path');
const P=require('./fingerprint_catalogue_20261029.cjs'),F=require('./family_discrimination_20261027.cjs'),D=require('./isomorph_selection_matched_20261028.cjs');
const root=path.resolve(__dirname,'..'),out=path.join(process.env.NOITA_REDTEAM_OUT||path.join(root,'results/red_team_replication_20261029'),'generated');
const protocol=JSON.parse(fs.readFileSync(path.join(root,'results/fingerprint_catalogue_20261029/PROTOCOL.json')));
const data=process.env.NOITA_DATA_ROOT;
for(const id of protocol.pilot.cells){
 const cell=protocol.cells.find(c=>c.id===id);
 const old=path.join(data,'results/fingerprint_catalogue_20261029/generated/pilot_'+id+'.jsonl');
 const rows=fs.existsSync(old)?fs.readFileSync(old,'utf8').trim().split('\n').filter(Boolean).map(JSON.parse):fs.readFileSync(path.join(root,'results/red_team_replication_20261029/STAGE2_BASELINE.csv'),'utf8').trim().split('\n').slice(1).map(l=>l.split(',')).filter(a=>a[0]===id).map(a=>({trial:+a[1],v:{F1:+a[2],F3:+a[3],F4:+a[4],F5:+a[5],F6:+a[6],off_overlap_failures:+a[7]}}));
 const trials=new Set(rows.map(x=>x.trial));if(id==='pure_rotation_D2'||id==='cycle83_anchor_site_D2')trials.add(0);
 const fd=fs.openSync(path.join(out,'packets_'+id+'.jsonl'),'w');
 for(const trial of trials){const p=P.source(trial,cell.dose),k=P.makeKey(cell,p.c.alphabet.length,trial),S=p.pt.map(s=>k.context?P.contextCodec(k,s):F.encode(k,s));
 const H=D.detect(S).canonical;fs.writeSync(fd,JSON.stringify({id,trial,S,H,old:rows.find(x=>x.trial===trial)?.v||null})+'\n');}
 fs.closeSync(fd);console.log(JSON.stringify({id,packets:trials.size}));
}
