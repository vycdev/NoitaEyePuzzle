"""Independent rational ordered-recipe census for ONE action, never joint keys.
This validates m=2, absent from the required N7 m=1 oracle comparison.
"""
import collections,itertools,json,subprocess
from fractions import Fraction as Q
from common import ROOT,save,clock,digest
C=Q(7836693,500000000)

def main():
    clock('stage2_m2_domain_check_before');rows=[]
    for tag in (270400000,270400001,270500000,270500001):
        packet=json.loads((ROOT/f'generated/solver/profile{tag}.input.json').read_text())
        answer=json.loads((ROOT/f'generated/evaluator/profile{tag}.answer.json').read_text());key=answer['key'];p=packet['params']
        n,a,f,m=[p[x] for x in ('n','a','f','m')];region=set(key['F']);pairs=list(itertools.combinations(range(n),2));weights={}
        for x,y in pairs:weights[x,y]=C/n*(Q(1,f)+Q(1,n-f)) if (x in region)!=(y in region) else (1-C)*Q(2,n*(f-1 if x in region else n-f-1))
        expected=collections.defaultdict(Q)
        for recipe in itertools.product(pairs,repeat=m):
            permutation=list(range(n));w=Q(1)
            for x,y in recipe:permutation[x],permutation[y]=permutation[y],permutation[x];w*=weights[x,y]
            expected[tuple(permutation)]+=w
        assert sum(expected.values())==1
        path=ROOT/f'generated/domain{tag}.input';target=path.with_suffix('.tsv')
        path.write_text(' '.join(map(str,[n,a,f,m,*key['S'],*key['read'],*key['F']]))+'\n')
        subprocess.run([str(ROOT/'generated/domain_check289'),str(path),str(target)],check=True)
        maximum=0.;normal_native=[Q(0)]*a;normal_reference=[Q(0)]*a;seen=set()
        for line in target.read_text().splitlines():
            permutation,mass,representative,flags=line.split('\t');perm=tuple(map(int,permutation.split(',')));assert perm not in seen;seen.add(perm)
            error=abs(float(Q(mass)-expected[perm]));maximum=max(maximum,error)
            assert error<2e-15 and error/max(1e-300,float(expected[perm]))<1e-12
            ps=list(map(int,representative.split(',')));replay=list(range(n))
            for i in range(m):x,y=ps[2*i:2*i+2];replay[x],replay[y]=replay[y],replay[x]
            assert tuple(replay)==perm
            for letter in range(a):
                legal=key['read'][letter] not in [key['S'][perm[r]] for r in key['read']]
                assert legal==(flags[letter]=='1')
                if legal:normal_native[letter]+=Q(mass);normal_reference[letter]+=expected[perm]
        assert seen==set(expected) and all(abs(float(x-y))<2e-14 for x,y in zip(normal_native,normal_reference))
        rows.append(dict(tag=tag,N=n,m=m,ordered_pair_recipes=len(pairs)**m,effective_actions=len(seen),mass_exact='1',maximum_action_mass_error=maximum,all_representative_recipes_reconstruct=True,all_no_double_flags_and_normalizers_match=True,native_sha256=digest(target)))
    save('DOMAIN_CHECK.json',dict(status='PASS',rows=rows,checkpoint=clock('stage2_m2_domain_check_checkpoint')))
    print(json.dumps(dict(status='PASS',rows=rows)),flush=True)
if __name__=='__main__':main()
