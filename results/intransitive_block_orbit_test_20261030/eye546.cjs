'use strict';
// Stage5 only. No source/key generation imported; single scientific target reading.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..');
const D=require('./detector.cjs'),F=require('./graph546.cjs');
const read=p=>JSON.parse(fs.readFileSync(p)),pin=p=>{const b=fs.readFileSync(p);return {bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex')};};
function main(){
 const gate=read(__dirname+'/PILOT_GATE.json');if(!gate.pass_gate)throw Error('pilot failed: Eye forbidden');
 const seal=read(__dirname+'/STAGE4_SEAL.json');
 for(const f of seal.files){const z=pin(path.resolve(ROOT,f.path));if(z.sha256!==f.sha256||z.bytes!==f.bytes)throw Error('seal mismatch '+f.path);}
 if(fs.existsSync(__dirname+'/EYE.json'))throw Error('Eye already read');
 const p=ROOT+'/data/derived/messages.json';if(!fs.existsSync(p))throw Error('EXTERNAL_BLOCKER: exact frozen raw Eye input missing; cannot re-detect');
 const raw=read(p),names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'],S=names.map(n=>raw.messages[n].values.slice(1));
 if(!F.same(S.map(s=>s.length),[98,102,117,101,136,123,118,119,113]))throw Error('geometry');
 const H=D.detect(S).H;
 const saved=read(ROOT+'/results/isomorph_selection_matched_20261028/DETECTOR_REPLAY.json').all_ordered_passages.filter(h=>h.i<h.j);
 if(!F.same(H,saved))throw Error('saved18-map detector mismatch');
 const z={...F.graph(H),before_utc:seal.utc,after_utc:new Date().toISOString(),raw_packet_reads:1,raw_packet_hashes:0,saved_map_replay_exact:true,readable_unknown_text:false,no_key_or_plaintext_fit:true};
 fs.writeFileSync(__dirname+'/EYE.json',JSON.stringify(z,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify(z));
}
if(require.main===module)main();
