from common import *
from fractions import Fraction as F
import sys,collections,math
sys.set_int_max_str_digits(0)

def audit():
    clock('delivery_before_final_audit');a=read('AUTHENTICATION.json');checked={}
    for r in a['records']:
        for pin in r['files']:
            path=REPO/pin['path'];assert path.stat().st_size==pin['bytes'] and digest(path)==pin['sha256'];checked[pin['path']]=pin['sha256']
    for name,pin in a['manifest_pins'].items():assert digest(REPO/name)==pin
    freeze=read('EXECUTION_FREEZE.json')
    for name,pin in freeze['code'].items():assert digest(ROOT/name)==pin,(name,'frozen_code_changed')
    assert digest(ROOT/'PROTOCOL.json')==freeze['protocol'] and digest(ROOT/'CONTROLS.json')==freeze['controls']
    for name,pin in read('COPY_PINS.json').items():assert digest(ROOT/name)==pin['sha256'] and digest(REPO/pin['source'])==pin['sha256']
    assert canonical(read('TABLES.json'))==canonical(read('generated/table_rebuild_empty/TABLES.json'))
    assert (ROOT/'TABLES.md').read_bytes()==(ROOT/'generated/table_rebuild_empty/TABLES.md').read_bytes()
    # Recompute the ceiling without an evaluator/answer read or truth index.
    limits={};gaps=[];outside=[];same=0
    for n in (7,9):
        cs=[]
        for r in (r for r in a['records'] if r['n']==n):
            exact=read(f'generated/exact/{r["stem"]}.json');w={int(i):F(q) for i,q in exact['weights'].items()};top=r['eligible_indices'];z=sum(w[i] for i in top);p={i:w[i]/z for i in top};sortedp=sorted(p.values(),reverse=True);gaps.append(sortedp[0]-sortedp[1]);cs.append(sortedp[0]);outside.append(1-sum(F(q) for i,q in exact['full_posteriors'].items() if int(i) in top));gi=max(w,key=w.get);assert gi in top;same+=gi==r['B2_index']
        c=sum(cs,F(0))/len(cs);s=read('CEILING.json')['summaries'][str(n)];lo,hi=map(F,s['I_C_bracket']);assert lo<=c<=hi and hi-lo<=F(1,2**48);limits[str(n)]=dict(exact_C_sha256=hashlib.sha256(str(c).encode()).hexdigest(),bracket=s['I_C_bracket'],bracket_width=float(hi-lo))
    assert same==100
    tables=read('TABLES.json');assert len(tables['rivals'])==108 and len(tables['validation'])==16 and len(tables['catalogues'])==8
    assert read('CONTROLS.json')['logic_fixes']==0
    save('TABLE_REBUILD.json',dict(status='PASS',empty_directory='generated/table_rebuild_empty',canonical_JSON_equal=True,Markdown_bytes_equal=True,table_names=list(tables),scientific_rows=108,output_json_sha256=digest(ROOT/'TABLES.json'),output_markdown_sha256=digest(ROOT/'TABLES.md')))
    save('FINAL_AUDIT.json',dict(status='PASS',authenticated_distinct_files=len(checked),all_historical_input_hashes_unchanged=True,all_frozen_execution_code_unchanged=True,all_copied_sources_unchanged=True,ceilings_recomputed_without_truth=True,ceilings=limits,min_exact_MAP_gap=float(min(gaps)),max_posterior_outside_A_tie=float(max(outside)),full_and_conditional_I_MAP_matches_B2=same,scorer_validation_ties=16,rebuild_catalogues=8,every_table_rebuilt=True,logic_repairs=0,format_repairs=0,scope='No new packet, tie, SAT candidate, N11 trial, rung, Eye input or answer outside the three named saved synthetic roots.',checkpoint=clock('delivery_final_audit_checkpoint')))
    print(read('FINAL_AUDIT.json'),flush=True)
if __name__=='__main__':audit()
