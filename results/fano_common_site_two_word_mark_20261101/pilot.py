from runtime import ROOT,clock,parse,write

def main():
    clock('full_size_effect_pilot');original=parse((ROOT/'generated/coldA/report.json').read_bytes());records=[]
    assert original['decision']['separates'] and original['observer']['bad_paths']==0
    for mode in ('M1','M2'):
        mutant=parse((ROOT/('generated/'+mode+'/report.json')).read_bytes())
        assert mutant['observer']['epsilon']==8 and mutant['decision']['single_equal']
        assert mutant['decision']['separates']==(mode=='M2')
        changed=sum(p!=q for p,q in zip(original['physical'],mutant['physical']))
        unchanged=88-changed;assert unchanged>=8
        for rep in ('plane',) if mode=='M1' else ('point','plane'):
            for A in (27,30):
                for name in ('id','rho'):
                    tag='zero7' if mode=='M1' else 'one76'
                    a=next(p for p in mutant['physical'] if (p['rep'],p['A'],p['name'],p['tag'])==(rep,A,name,tag))
                    b=next(p for p in original['physical'] if (p['rep'],p['A'],p['name'],p['tag'])==(rep,A,name,tag))
                    assert a['data']['events'][1][1]==(1 if mode=='M1' else 9)
                    assert b['data']['events'][1][1]==(2 if mode=='M1' else 8)
                    assert not a['data']['source_ok'] and a['data']['source_bad']>0
        records.append({'mode':mode,'changed':changed,'unchanged':unchanged,'summary':mutant['observer'],
            'C':parse((ROOT/('generated/'+mode+'/C.json')).read_bytes())})
    write(ROOT/'PILOT.json',{'status':'PASS_EXACT_FULL_SIZE_EFFECTS','mutants':records,
        'statistical_power':'not claimed; deterministic equations, no matched passive-source nulls'})
    clock('full_size_effect_pilot',True)
if __name__=='__main__':main()
