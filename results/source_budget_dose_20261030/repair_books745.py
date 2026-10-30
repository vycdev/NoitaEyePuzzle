from common745 import *
import shutil

def run():
 d=G/'donor_repair1_incomplete';d.mkdir(exist_ok=False)
 for n in ('source745.cjs','source_audit745.py','controls745.py','preflight745.py','run745.py','SETTINGS.json'):shutil.copyfile(P/n,d/n)
 for n in ('source_audit_redraw.jsonl','source_worker.log','debug_donor.json'):shutil.copyfile(G/n,d/n)
 x=load(P/'REPAIRS.json');x['wrong_value_logic'].append(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),issue='First corrected source audit stops before summary: public book objects use book.book, not book.id. Original743 and copied word caches keyed undefined reuse the first book word list across later books. Combining inherited real coordinates with those aliases exposes inconsistent donor characters. The incomplete360-row audit is preserved and excluded.',fix='Use actual book.book for every own lexical cache and donor tag; spell RECORD_SLOTS recipe with correct per-book words while preserving its seed, pre-draw order, card lengths and slot rule. Pinned743 source stays byte-identical and is retained for baseline/curves/audit. All settings unchanged. Fresh source745012000+, frontier745062000+.',fresh_source_namespace=745012000,fresh_frontier_namespace=745062000));save('REPAIRS.json',x)
 p=P/'source745.cjs';s=p.read_text();s=s.replace('book.id','book.book')
 insert='''function recordSeed(trial,b,book){
 const r=S.rng('source','RECORD_SLOTS',trial),ww=words(book);
 const word=()=>{const w=ww[r.below(ww.length)];return [...w.text].map((x,j)=>({a:book.alphabet.indexOf(x),p:book.book+':'+(w.at+j)}));};
 const contiguous=n=>{const w=ww[r.below(ww.length)],at=Math.min(w.at,book.text.length-n);return [...book.text.slice(at,at+n)].map((x,j)=>({a:book.alphabet.indexOf(x),p:book.book+':'+(at+j)}));};
 Array.from({length:64},word);const cards=Array.from({length:4},()=>contiguous(28+r.below(9)));contiguous(29);Array.from({length:8},word);
 let pt=b.pt.map(s=>s.slice()),provenance=pt.map((s,i)=>s.map((x,t)=>'protected:'+i+':'+t));
 for(let i=0;i<9;i++){let z=[];for(let j=0;j<8;j++){for(let k=0;k<1+(i+j)%2;k++)z.push(...word());z.push(...cards[j%3]);}let n=S.L[i]-S.OPEN[i]-1;pt[i].splice(S.OPEN[i]+1,n,...z.slice(0,n).map(x=>x.a));provenance[i].splice(S.OPEN[i]+1,n,...z.slice(0,n).map(x=>x.p));}
 return {pt,provenance};
}
'''
 s=s.replace('function make(law,trial,b=null){',insert+'function make(law,trial,b=null){').replace("S.make('RECORD_SLOTS',trial,b)","recordSeed(trial,b,book)")
 s=s.replace('module.exports={...S,make,audit,rng,settings,inheritedProvenance};','module.exports={...S,make,audit,rng,settings,inheritedProvenance,recordSeed};');p.write_text(s)
 p=P/'source_audit745.py';s=p.read_text().replace('745011000','745012000').replace('source_audit_redraw.jsonl','source_audit_final.jsonl');p.write_text(s)
 p=P/'controls745.py';s=p.read_text().replace('serialized_controls_attempt3','serialized_controls_attempt4').replace('adapter_controls_attempt3','adapter_controls_attempt4').replace('745042000','745043000').replace('controls_empty_rebuild_attempt3','controls_empty_rebuild_attempt4').replace('source_audit_redraw.jsonl','source_audit_final.jsonl');p.write_text(s)
 p=P/'preflight745.py';s=p.read_text().replace("G/'state_controls_redraw'","G/'state_controls_final'").replace('source_audit_redraw.jsonl','source_audit_final.jsonl').replace('source_eight_regenerated_redraw.jsonl','source_eight_regenerated_final.jsonl').replace('sealed_state_empty_rebuild_redraw','sealed_state_empty_rebuild_final');p.write_text(s)
 p=P/'run745.py';s=p.read_text().replace('frontier_redraw','frontier_final').replace('745061000','745062000');p.write_text(s)
 p=P/'donor_controls745.py';s=p.read_text().replace('source_audit_redraw.jsonl','source_audit_final.jsonl');p.write_text(s)
 x=load(P/'SETTINGS.json');x['logic_correction2']='Correct public book identity and per-book word cache; preserve recipe/dials, redraw sources745012000+, frontier745062000+. Incomplete repair1 archived.';save('SETTINGS.json',x)
 clock('logic_repair2_checkpoint')
if __name__=='__main__':run()
