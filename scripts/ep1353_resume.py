"""Resume the exact census after a call cap, by a disjoint source partition.

The frozen predictor, original enumerator, inputs and full key space stay fixed.
Each of the eight source texts is counted in a separate sequential call to the
SAME binary. Distinct texts partition the support counts; sum keys and union
text IDs. This changes scheduling only. Completed cells are replayed from disk.
"""
from ep1353_common import *
import copy
import subprocess
import ep1353_stage2 as stage


def run():
    clock('stage2_resume_before')
    actual_run=subprocess.run
    schedule=[]
    binary=str(G/'ep1353_census')
    failed=G/'cell07_out.json'
    if failed.exists() and failed.stat().st_size==0:
        failed.rename(G/'cell07_capped_empty.json')
    dump('CALL_CAP_CORRECTION',dict(original_cell=7,returncode=5,
        bound_seconds=285,original_attempt='Preserved empty output; no count or selected result from capped enumeration.',
        correction='Partition the eight fixed candidate plaintexts, run the unchanged binary sequentially once per source text, sum supporting keys and union text IDs.',
        predictor_changed=False,enumerator_changed=False,fixtures_changed=False,
        pass_rule_changed=False,known_fraction_rule_changed=False,
        code=pin(ROOT/'scripts/ep1353_resume.py')))

    def intercept(args, *positional, **kwargs):
        if args and str(args[0])==binary:
            inp,out=map(Path,args[1:3])
            if out.exists() and out.stat().st_size:
                got=json.loads(out.read_text())
                if got.get('status')=='COMPLETE':
                    clock('stage2_reuse_complete_output',input=inp.name)
                    return subprocess.CompletedProcess(args,0)
            if inp.name=='cell07.txt':
                original=json.loads((G/'cell07.json').read_text());answers=[]
                for ti,text in enumerate(original['language']):
                    clock('stage2_partition_before',cell=7,text_id=ti)
                    shard=copy.deepcopy(original);shard['language']=[text]
                    lines=stage.serialize(shard).splitlines()
                    fields=lines[0].split();fields[4]='1';lines[0]=' '.join(fields)
                    sin=G/f'cell07_part{ti}.txt';sout=G/f'cell07_part{ti}_out.json'
                    sin.write_text('\n'.join(lines)+'\n')
                    if not sout.exists() or not sout.stat().st_size:
                        actual_run([binary,str(sin),str(sout)],check=True,timeout=299)
                    got=json.loads(sout.read_text());assert got['status']=='COMPLETE'
                    for witness in got['witnesses']:
                        assert witness['text_id']==0;witness['text_id']=ti
                    for kind in (0,1):
                        for rung in got['counts'][kind]:
                            assert rung['text_ids'] in ([],[0])
                            rung['text_ids']=[ti] if rung['text_ids'] else []
                    answers.append(got)
                    schedule.append(dict(text_id=ti,input=pin(sin),output=pin(sout),seconds=got['seconds']))
                    dump('PARTITION',dict(status='PARTIAL' if ti<7 else 'COMPLETE',cell=7,parts=schedule,
                        unchanged_binary=pin(binary),sequential=True))
                    clock('stage2_partition_checkpoint',cell=7,text_id=ti,seconds=got['seconds'])
                merged=copy.deepcopy(answers[0]);merged['witnesses']=sum([g['witnesses'] for g in answers],[])
                merged['row_tuple_text_trials']=sum(g['row_tuple_text_trials'] for g in answers)
                merged['seconds']=sum(g['seconds'] for g in answers)
                merged['max_native_call_seconds']=max(g['seconds'] for g in answers)
                merged['sequential_source_partitions']=8
                for kind in (0,1):
                    for f in range(4):
                        texts=sorted(set(t for g in answers for t in g['counts'][kind][f]['text_ids']))
                        merged['counts'][kind][f]=dict(keys=sum(g['counts'][kind][f]['keys'] for g in answers),
                            texts=len(texts),text_ids=texts)
                assert all(g['all_keys']==merged['all_keys'] and g['row_options']==merged['row_options'] for g in answers)
                out.write_text(json.dumps(merged,indent=2)+'\n')
                return subprocess.CompletedProcess(args,0)
        return actual_run(args,*positional,**kwargs)

    subprocess.run=intercept
    try:
        stage.run()
    finally:
        subprocess.run=actual_run
    clock('stage2_resume_checkpoint')


if __name__=='__main__':
    run()
