"""Independent arithmetic recount of owned native calls and physical witnesses."""
import sys;sys.dont_write_bytecode=True
from m81_1054_common import *
def parse_packet(path):
    z=list(map(int,Path(path).read_text().split()));B=z[0];at=1;rows=[]
    for _ in range(B):n=z[at];at+=1;rows.append(z[at:at+n]);at+=n
    assert at==len(z);return rows
def decode_and_replay(model,key,cipher,n,a):
    k,u,v,q=key;assert 1<=k<n and 0<=u<n-1 and 0<=v<n-1 and 0<=q<n
    p=[]
    for row in cipher:
        before=0;z=q;text=[]
        for y in row:
            h=u*before+v*before**2 if model=='QROW' else u*sum(range(before+1))+v*(before%3)
            legal=[x for x in range(a) if (z+k*(1+(x+h)%(n-1)))%n==y]
            assert len(legal)==1;x=legal[0];text.append(x);before=x;z=y
        # Replay in a second explicit forward pass.
        before=0;z=q;out=[]
        for x in text:
            h=u*before+v*before**2 if model=='QROW' else u*sum(range(before+1))+v*(before%3)
            z=(z+k*(1+(x+h)%(n-1)))%n;out.append(z);before=x
        assert out==row;p.append(text)
    return p
def main():
    clock('stage5_recount_start')
    calls=[json.loads(s) for s in (G/'calls.jsonl').read_text().splitlines()]
    checks=[json.loads(s) for s in (G/'independent_calls.jsonl').read_text().splitlines()]
    labels=[r['label'] for r in calls];assert len(labels)==len(set(labels))
    physical_witnesses=physical_chars=selected_chars=0;mutants=0;by_role=collections.defaultdict(lambda:dict(calls=0,starts=0,events=0,keys=0))
    audit=[];inherited_eye_inputs=[]
    for r in calls:
        role=r['label'].split('_')[0];by_role[role]['calls']+=1
        out=read(ROOT/r['output']['path']);assert sha(ROOT/r['output']['path'])==r['output']['sha256']
        assert out['status']=='COMPLETE' and len(out['keys'])==r['keys'] and out['starts']==r['starts'] and out['decoded_events']==r['decoded_events'] and out['finalizer_calls']==r['finalizer_calls']
        by_role[role]['starts']+=out['starts'];by_role[role]['events']+=out['decoded_events'];by_role[role]['keys']+=len(out['keys'])
        if r['supplied_key']:assert out['starts']==1
        else:assert out['starts']==(r['n']-1)**3*r['a']
        eye=role=='eye'
        if eye:
            # Stage4 already authenticated/replayed every Eye packet in the independent
            # census. No actual or derived Eye input is reopened during closeout.
            assert not out['keys'],'Any Eye key requires immediate report, not routine closeout'
            inherited_eye_inputs.append(r['input']);continue
        assert sha(ROOT/r['input']['path'])==r['input']['sha256']
        if r['fault']:
            mutants+=1;continue
        cipher=parse_packet(ROOT/r['input']['path']);charcount=sum(map(len,cipher))
        for key in out['keys']:
            plain=decode_and_replay(r['model'],key,cipher,r['n'],r['a']);physical_witnesses+=1;physical_chars+=charcount
            if key==out['selected_key']:assert plain==out['plaintext'];selected_chars+=charcount
        audit.append(dict(label=r['label'],witnesses=len(out['keys']),reencrypted_characters=charcount*len(out['keys'])))
    for r in checks:
        out=read(ROOT/r['output']['path']);primary=read(ROOT/r['primary_output']['path'])
        assert sha(ROOT/r['output']['path'])==r['output']['sha256'] and out['keys']==primary['keys'] and out['whole_keys']==r['whole_keys'] and out['events']==r['events']
    c=read(R/'CONTROLS1054.json');pilot=read(R/'PILOT1054.json');gate=read(R/'GATE1054.json');eye=read(R/'EYE1054.json')
    assert c['reduced_sets']==24 and c['caught_faults']==6 and len(c['supplied_truths'])==8
    assert all(g['owner_pass'] and g['residual_equivalence_certified'] for g in pilot['grades']+gate['grades'])
    for phase in ['PILOT','GATE']:
        seal=read(R/f'{phase}_OUTPUT_SEAL1054.json');assert seal['all_outputs_sealed_before_answer_reveal']
        for r in seal['outputs']:assert sha(ROOT/r['output']['path'])==r['output']['sha256']
    write(R/'RECOUNT1054.json',dict(status='PASS',primary_calls=len(calls),primary_by_role=dict(by_role),primary_starts=sum(r['starts'] for r in calls),primary_decoded_events=sum(r['decoded_events'] for r in calls),primary_finalizer_calls=sum(r['finalizer_calls'] for r in calls),independent_calls=len(checks),independent_whole_keys=sum(r['whole_keys'] for r in checks),independent_events=sum(r['events'] for r in checks),sensitive_mutant_calls=mutants,reduced_complete_sets=24,reduced_whole_keys_checked=24*320,physical_witnesses=physical_witnesses,physical_reencrypted_characters=physical_chars,selected_reencrypted_characters=selected_chars,per_call_witness_audit=audit,eye_primary_calls=eye['parent_primary_calls'],eye_null_primary_calls=eye['nulls'],eye_reencrypted_characters=sum(x.get('reencrypted_characters',0) for x in eye['models']),eye_inputs_inherited_without_reopening=inherited_eye_inputs,gate_selected_characters=sum(g['reencrypted_characters'] for g in gate['grades']),pilot_selected_characters=sum(g['reencrypted_characters'] for g in pilot['grades']),public_source_fetch_attempts=10,compiler_calls=3,scientific_process_scope='All production engine calls, all injected-mutant engine calls, all independent forward-chart calls, and every lawful primary key witness. Python source-window rejection draws are generator work, not native recovery calls; their counts and offsets are preserved in answer provenance. Metadata Git operations are not scientific census calls.'))
    write(R/'DOMAIN_CORRECTIONS1054.json',dict(status='ACCOUNTING_CORRECTION_ONLY_FOR_UNTESTED_DUPLICATES',reason='The frozen catalogue reused the generic context-model key fields in its four dropped duplicate rows. Corrected domains below; all8 tested models retain exactly82^3*83 keys. No scientific rerun, changed gate or new coverage.',duplicates=[dict(id='DIFF83',mechanical_bits=math.log2(82*83),to_deduce_bits=0,whole_keys=82*83,scope='Fixed A27 code increment, unknown scalar/reset; historical C1 variant already tested.'),dict(id='LENGTHDECK',mechanical_bits=math.log2(729),to_deduce_bits=5,whole_keys=729*32,scope='Illustrative historical32-entry complete length-derived naming menu with all729 A4 roots; explicitly out of scope.'),dict(id='OPENBOOK',mechanical_bits=math.log2(729),to_deduce_bits=math.lgamma(84)/math.log(2)+math.log2(1534),whole_bits=math.log2(729)+math.lgamma(84)/math.log(2)+math.log2(1534),scope='Illustrative existing1534-opening menu plus arbitrary83-card naming; not proposed for testing.'),dict(id='PASSAGETIE',mechanical_bits=math.log2(729),to_deduce_bits=math.lgamma(84)/math.log(2),whole_bits=math.log2(729)+math.lgamma(84)/math.log(2),scope='Nominal A4 keyword/free-naming domain before any proven tie reduction; running1053 question, not tested.' )],tested_models=dict(whole_keys=82**3*83,whole_bits=math.log2(82**3*83),mechanical_bits=math.log2(82*83),context_row_bits=math.log2(82**2),all_four_fields_unknown=True)))
    clock('stage5_recount_complete',primary_calls=len(calls),independent_calls=len(checks),witnesses=physical_witnesses,reencrypted=physical_chars)
if __name__=='__main__':main()
