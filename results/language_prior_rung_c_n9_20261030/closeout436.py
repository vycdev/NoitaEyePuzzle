"""Post-seal integrity/leakage audit and compact generated manifest."""
import datetime,json,math,os
from common import ROOT,REPO,save,clock,digest
from language436 import normalize,log2_prob

def main():
    clock('closeout_before')
    from experiment436 import assert_freeze
    assert_freeze()
    design=json.loads((ROOT/'SOURCE_DESIGN.json').read_text());lm=json.loads((ROOT/'generated/language_model.json').read_text())
    maxnorm=max(abs(sum(2**v for v in tab[i:i+3])-1.) for tab in lm['log2_tables'] for i in range(0,len(tab),3))
    assert maxnorm<1e-12
    # Exact whole-body/string containment audit, using public text and only
    # newly generated, already-sealed synthetic answers. Never alters samples.
    training=[];validation=[]
    for row in design['books']:
        x=normalize((REPO/row['path']).read_bytes());n=len(x)
        training.append(bytes(x[:int(.6*n)]));validation.append(bytes(x[int(.6*n):int(.75*n)]))
    overlaps=[];bodies=0;answers=[]
    for stage in ['PILOT','DEVELOPMENT','RUNG']:
        result=json.loads((ROOT/(stage+'.json')).read_text())
        if not result.get('rows'):continue
        for row in result['rows']:
            tag=row['tag'];answer=json.loads((ROOT/f'generated/evaluator/packet{tag}.answer.json').read_text());answers.append(tag)
            for b,body in enumerate(answer['plaintext']):
                bodies+=1;pattern=bytes(body)
                for group,seqs in [('training',training),('validation',validation)]:
                    for j,seq in enumerate(seqs):
                        if pattern in seq:overlaps.append(dict(tag=tag,body=b,partition=group,book=design['books'][j]['book']))
    assert not overlaps,'Exact planted-body leakage found; report without retuning'
    # Historical inputs are checked again; new research cannot mutate pins.
    v4=REPO/'results/ciphertext_only_n9_v4_20261030'
    rows=json.loads((ROOT/'V4_PINS.json').read_text())
    for p,row in rows.items():
        source=v4/p if row['status']=='MATCH' else __import__('pathlib').Path('/Users/vycdev/code/NoitaEyePuzzle-lane5')/'results/ciphertext_only_n9_v4_20261030'/p
        assert digest(source)==row['sha256']
    c=clock('integrity_checkpoint')
    save('FINAL_AUDIT.json',dict(status='PASS',LM_conditional_normalization_max_error=maxnorm,source_partitions_disjoint=True,
        exact_planted_bodies_checked=bodies,plant_tags=answers,exact_body_substring_leaks=overlaps,all_v4_pins_preserved=True,
        source_window_selection='Frozen location-only partition; no solver-score sampling or posthoc replacement.',
        workers=1,subagents=0,helper_processes_remaining=0,checkpoint=c))
    files=[]
    for p in sorted((ROOT/'generated').rglob('*')):
        if p.is_file():files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=digest(p)))
    save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(r['bytes'] for r in files),file_count=len(files),checkpoint=clock('manifest_checkpoint')))
    clock('closeout_checkpoint')

if __name__=='__main__':main()
