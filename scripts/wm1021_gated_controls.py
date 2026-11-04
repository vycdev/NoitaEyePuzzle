"""Exhaustive sparse controls for exact1011lineage, before power reuse."""
from wm1021_common import *
from wm1021_designs import *
from wm1021_controls import reduced,oracle,signature
from wm1021_search import call
from wm1021_whole_run import packet
def oldpacket(path):
    z=iter(Path(path).read_text().split());N,A,B=[int(next(z))for _ in range(3)]
    header=[next(z)for _ in range(8)];ds=[]
    for _ in range(4):ds.append([int(next(z))for _ in range(int(next(z)))])
    q=[int(next(z))for _ in range(N)];ct=[];cr=[]
    for _ in range(B):
        n,k=int(next(z)),int(next(z));ct.append([int(next(z))for _ in range(n)]);cr.append([int(next(z))for _ in range(k)])
    assert not list(z);return dict(N=N,A=A,domains=ds,fixed=q,ct=ct,crib=cr,e=int(header[6]),orth=bool(int(header[7])))
def main():
    clock('stage2_gated_controls_before');actions,table=reduced();rows=[];faults=set();specs=menu()[:10]+menu()[-2:]
    for i,spec in enumerate(specs):
        p=oldpacket(G/'inputs'/f'FINITE_tolerant_{i:02}.in');want=oracle(p['ct'],p['crib'],actions,e=p['e'])
        s,hs=call(f'GATED_FINITE_{i:02}','gated',**p,cap=20,mode=1,limit=100000,table=table)
        got={signature(h,'gated',p['ct'],actions)for h in hs}
        assert s['status']in ['EXHAUSTIVE','EMPTY']and got==want,(i,len(got),len(want),s)
        rows.append(dict(i=i,keys=len(got),set_sha256=digest(sorted(got)),input_sha256=s['input_sha256'],output_sha256=s['output_sha256']))
        for w,q,text in got:
            correct=[invert(list(r),spec)for r in text]
            for name,bad in [('wrong_design',menu()[0]if spec['id']!='REV'else menu()[1]),('wrong_parameter',menu()[3])]:
                if [invert(list(r),bad)for r in text]!=correct:faults.add(name)
            if list(map(list,text))!=correct:faults.add('not_inverted')
    assert len(faults)==3
    from wm1021_physical import decode,encrypt
    full=[]
    for A in [27,30]:
        p=packet(G/'inputs'/f'SCORE_A{A}_REV_LDS.in');w=[d[0]for d in p['domains']];pt=decode('M61_A4',w,p['fixed'],p['ct'],A)
        assert pt and encrypt('M61_A4',w,p['fixed'],pt,A)==p['ct']
        cr=[r[:n]for r,n in zip(pt,SHAPE)]
        for row in cr:row[-1]=(row[-1]+1)%A
        paired=[]
        for baseline in [True,False]:
            s,hs=call(f'GATED_FULL_A{A}_'+('old'if baseline else'adapted'),'gated',p['ct'],cr,A,
                fixed=p['fixed'],domains=p['domains'],e=1,orth=True,cap=10,baseline=baseline)
            assert len(hs)==1 and hs[0]['q']==p['fixed']and hs[0]['text']==pt
            paired.append(dict(input_sha256=s['input_sha256'],output_sha256=s['output_sha256'],witness_sha256=digest(hs[0])))
        assert paired[0]['input_sha256']==paired[1]['input_sha256']and paired[0]['witness_sha256']==paired[1]['witness_sha256']
        full.append(dict(A=A,characters=1027,exact_complete_witness_equal=True,pair=paired))
    write(R/'GATED_CONTROLS1021.json',dict(passed=True,reduced_sets=rows,full_original_1011_comparisons=full,
        faults=sorted(faults),oracle_paid_keys=12*2880,source=read(R/'GATED_BUILD1021.json'),
        qualification='These validate the corrected1011lineage adapter. Earlier1001adapter controls/results stay developmental and are not silently renamed.'))
    clock('stage2_gated_controls_checkpoint',sets=12,full_comparisons=2,faults=3)
if __name__=='__main__':main()
