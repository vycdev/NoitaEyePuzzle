"""Preparation controls and measured whole-pipeline overhead before freeze."""
import json,shutil,subprocess,time
from fractions import Fraction as Q
import common463 as c
c.install()
from controls463 import native_input

def main():
    c.clock('overhead_preparation_before')
    oracle=c.history();checks=[]
    from source_probability import probability
    for i in range(12):
        path=c.ROOT/f'generated/tiny{463000000+i}.native'
        # Tiny full enumerator uses a different TSV format: turn class texts
        # into ordinary native records solely for the support replay.
        src=path.with_suffix('.v4.tsv');target=path.with_suffix('.filter.tsv')
        texts=sorted(set(line.split('\t')[0] for line in src.read_text().splitlines()))
        target.write_text(''.join('0\t0\t0\t-\t'+t+'\n' for t in texts))
        flags=path.with_suffix('.flags')
        subprocess.run([str(c.ROOT/'generated/filter463'),str(path),str(target),str(flags)],check=True)
        # Reconstruct this preparation case's parameters without answer access.
        n=6 if i<10 else 7;p=oracle.parameters(n,1)
        p.update(lengths=[11]*9,a=3,m=1,motif_min=2,motif_max=2,motif_offsets=[2,3])
        for line in flags.read_text().splitlines():
            text,flag=line.split('\t');exact=probability(p,oracle.split(tuple(map(int,text)),p['lengths']))
            assert bool(exact)==bool(int(flag))
        checks.append(dict(tag=463000000+i,classes=len(texts),all_zero_tests_match_Fraction=True))
    prior=c.REPO/'results/ciphertext_only_n11_v4_20261030'
    packet=json.loads((c.ROOT/'generated/solver/packet425200000.input.json').read_text())
    path=native_input(packet,c.ROOT/'generated/solver/overhead.native')
    target=path.with_suffix('.tsv');shutil.copyfile(prior/'generated/solver/development425200000_r0.tsv',target)
    flags=path.with_suffix('.support.tsv');t=time.monotonic()
    subprocess.run([str(c.ROOT/'generated/filter463'),str(path),str(target),str(flags)],check=True)
    filtering=time.monotonic()-t
    support={s:bool(int(v)) for s,v in (line.split('\t') for line in flags.read_text().splitlines())}
    # A deterministic spread of complete N11 rows, covering both Boolean results.
    texts=sorted(support);indices=sorted(set([*range(min(8,len(texts))),*range(0,len(texts),max(1,len(texts)//64))]))
    for j in indices:
        text=texts[j];exact=probability(packet['params'],oracle.split(tuple(map(int,text)),packet['params']['lengths']))
        assert bool(exact)==support[text],('N11 support disagreement',j)
    row=next(r for r in json.loads((prior/'DEVELOPMENT.json').read_text())['rows'] if r['tag']==425200000)
    from solver463 import score
    result=score(packet,'overhead',row['native_runs'][0]['stats'],support)
    overhead=result['stats']['postprocessing_seconds']+filtering
    c.save('PREPARATION.json',dict(status='PASS',tiny_support_controls=checks,N11_source_support_checks=len(indices),native_catalogue_classes=len(support),positive_classes=sum(support.values()),postprocessing_seconds=result['stats']['postprocessing_seconds'],filter_seconds=filtering,measured_overhead_per_seed=overhead,overhead_packet=425200000,overhead_source_catalogue_sha256=c.digest(target),checkpoint=c.clock('overhead_preparation_checkpoint')))
    print(json.dumps(dict(status='PASS',overhead=overhead,classes=len(support),positive=sum(support.values()))),flush=True)

if __name__=='__main__':main()
