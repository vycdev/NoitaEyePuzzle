"""Deterministic implementation correction before Eye access; frozen definitions unchanged."""
import json
from pathlib import Path
import shutil
import sys
sys.dont_write_bytecode=True
import b_decomposition_20261029 as B

def main():
    B.verify();B.clock('Stage3 allocation audit before correction')
    assert not (B.GEN/'Eye.json').exists(),'correction must precede Eye access'
    src=B.GEN/'main_packets.jsonl';original=src.read_text().splitlines();rows=[json.loads(s) for s in original]
    p=B.read('PROTOCOL.json');counts=p['sample_sizes']['main'];desired={law:set(B.balanced(p['namespaces']['main'],n)) for law,n in counts.items()}
    existing={(r['id'],r['trial']):(r,s) for r,s in zip(rows,original)}
    excluded=[r for r in rows if r['trial'] not in desired[r['id']]]
    jobs=[dict(stage='main',id=law,trial=t,key_trial=t) for law in counts for t in sorted(desired[law]) if (law,t) not in existing]
    assert excluded and jobs and all(r['id']=='S01' for r in excluded+jobs)
    # Keep every original byte, including excluded packets and computed summary.
    shutil.copyfile(src,B.GEN/'main_prefix_misallocation_packets.jsonl')
    shutil.copyfile(B.OUT/'COHORTS.json',B.GEN/'COHORTS_prefix_misallocation.json')
    before={law:dict(n=sum(r['id']==law for r in rows),en=sum(r['id']==law and r['language']=='en' for r in rows),fi=sum(r['id']==law and r['language']=='fi' for r in rows)) for law in counts}
    jobfile=B.GEN/'allocation_completion_jobs.json';jobfile.write_text(json.dumps(jobs));dst=B.GEN/'allocation_completion_packets.jsonl';B.node('batch',jobfile,dst)
    for line in dst.read_text().splitlines():
        r=json.loads(line);existing[(r['id'],r['trial'])]=(r,line)
    final=[];lines=[]
    for t in B.balanced(p['namespaces']['main'],max(counts.values())):
        for law in counts:
            if t in desired[law]:
                r,line=existing[(law,t)];final.append(r);lines.append(line)
    assert len(final)==640
    src.write_text('\n'.join(lines)+'\n')
    # Reuse the frozen analysis function with generation bypassed, no new draws.
    B.generate=lambda stage,counts:final
    B.main_cohorts()
    B.save('ALLOCATION_CORRECTION.json',dict(status='CORRECTED_BEFORE_EYE',reason='Original generate used prefix of balanced256 for128 S01; protocol requires balanced(base,n) separately for each law.',
      original_counts=before,excluded_trial_ids=[r['trial'] for r in excluded],completed_trial_ids=[r['trial'] for r in jobs],
      excluded_packets=len(excluded),new_packets=len(jobs),selection='Only deterministic frozen balanced(main_base,128) trial membership; no score-based selection, new source law, key prior, component, gate or retuning.',
      preservation=[B.pin(B.GEN/'main_prefix_misallocation_packets.jsonl'),B.pin(B.GEN/'COHORTS_prefix_misallocation.json')],
      corrected_packet_file=B.pin(src),m8_full_unchanged=True,original_script_unchanged=True,Eye_reads_before_correction=0,driver=B.pin(Path(__file__))))
    B.clock('Stage3 allocation correction complete checkpoint')
if __name__=='__main__':main()
