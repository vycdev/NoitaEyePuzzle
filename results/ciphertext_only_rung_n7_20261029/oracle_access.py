"""Two exact oracle replays, eight preselected development exports only."""
import datetime,itertools,json,subprocess,time
from fractions import Fraction as F
from common import ROOT,REPO,save,clock,digest,canon,history

def main():
    clock('stage1_before');oracle=history();oldroot=REPO/'results/full_partition_scaling_20261029'
    tags=list(range(197450000,197450008))
    save('CONTRACT.json',dict(namespace=270000000,development_tags=tags,untouched_tags='197450008..197450063',
        accuracy='1 - min over ONE global anonymous letter permutation of Hamming distance / total characters',
        success='>=.98 aligned accuracy; legal returned key exactly re-encrypts all messages; every residual difference certified by two legal key/text pairs with the identical named ciphertext',
        radius=9,development_pass='>=6 of8',rung_pass='>=3 of4 fresh plants and0 of4 accepted matched nulls',
        synthetic_only=True,owner_gate_credit=0,blindness='process/dataflow withholding; not permission-isolated'))
    source=oldroot/'posterior.cpp';target=ROOT/'oracle_197.cpp';target.write_bytes(source.read_bytes())
    subprocess.run(['clang++','-O3','-std=c++17',str(target),'-o',str(ROOT/'generated/posterior_enumerator')],check=True)
    rows=[]
    for i,tag in enumerate(tags):
        p,ct,ans=oracle.make_case(7,4,tag)
        save(f'generated/solver/dev{tag}.input.json',dict(tag=tag,params=p,ciphertext=ct))
        save(f'generated/evaluator/dev{tag}.answer.json',ans)
        if i>=2:continue
        before=time.monotonic();replay=oracle.posterior(p,ct,f'replay{tag}',300)
        sealed=digest(ROOT/f'generated/posterior/replay{tag}.json')
        replay=json.loads((ROOT/f'generated/posterior/replay{tag}.json').read_text())
        saved=json.loads((oldroot/f'generated/posterior/case{tag}.json').read_text())
        scientific=['normalized_weights','selected_center','ball_lower_exact','ball_upper_exact','Bayes_class_exact','posterior98_attainable','posterior98_unattainable','marginal_named_q_probability','coefficient_sha256']
        equal={field:replay[field]==saved[field] for field in scientific};assert all(equal.values()),equal
        maximum=max(F(w['posterior']) for w in replay['normalized_weights'])
        maptext=min(tuple(w['plaintext']) for w in replay['normalized_weights'] if F(w['posterior'])==maximum)
        rows.append(dict(tag=tag,equal=equal,MAP_sha256=__import__('hashlib').sha256(bytes(maptext)).hexdigest(),MAP_posterior=str(maximum),ball98=replay['posterior98_attainable'],ball_lower=replay['ball_lower_exact'],seconds=time.monotonic()-before,seal=sealed))
    save('ORACLE_ACCESS.json',dict(status='PASS',rows=rows,checkpoint=clock('stage1_checkpoint')))
    print(json.dumps(dict(status='PASS',rows=rows)),flush=True)
if __name__=='__main__':main()
