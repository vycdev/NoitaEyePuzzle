"""Prospective coverage extension: both tracked labels repeat in each window."""
import hashlib, importlib.util, itertools, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

def save(name,data):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(data,f,indent=2);f.write('\n')

def main():
    if sys.flags.optimize:raise ValueError('optimized mode')
    paths=['scripts/prefix_pair_unary_baseline.py','results/prefix_pair_solver_v1/solver.py',str(Path(__file__).relative_to(ROOT).as_posix())]
    save('STARTED.json',{'sources':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},
        'reason':'Earlier short controls found strict reductions but none with both tracked labels occurring twice, which is required by the proposed actual window selector.',
        'menu':'N4; all sequences of lengths6,7,8 with no adjacent repeats, containing at least two0 and two1; track(0,1). First-rank priors ALL or NO1; every later domain excludes1 due to no observed adjacent repeat. One-card fixed point followed by exact pair supports.',
        'cap':100000,'seeds':None,'criterion':'Pair supports must be subsets of the unary fixed point; count strict cases, do not require them; no caps promoted to conclusions. No Eye input.'})
    base=load('unary','scripts/prefix_pair_unary_baseline.py')
    pairmod=load('pair','results/prefix_pair_solver_v1/solver.py')
    cases=[];strict=[];unary_empty=0;caps=0
    for length in (6,7,8):
        for cipher in itertools.product(range(4),repeat=length):
            if cipher.count(0)<2 or cipher.count(1)<2 or any(a==b for a,b in zip(cipher,cipher[1:])):continue
            for prior in ('ALL','NO1'):
                domains=[([0,1,2,3] if prior=='ALL' else [0,2,3])]+[[0,2,3] for _ in cipher[1:]]
                unary=base.unary_fixedpoint(4,cipher,(0,1),domains)
                if unary['status']=='INFEASIBLE_UNARY':unary_empty+=1
                pair=pairmod.solve_pair(4,list(cipher),(0,1),unary['domains'],transition_cap=100000)
                if pair['status']=='UNKNOWN_CAP':caps+=1
                elif any(not set(a).issubset(b) for a,b in zip(pair['rank_supports'],unary['domains'])):raise ValueError('support expansion')
                row={'cipher':list(cipher),'prior':prior,'unary':unary,'pair':pair}
                is_strict=unary['status']=='NONEMPTY_UNARY_FIXEDPOINT' and pair['status']!='UNKNOWN_CAP' and pair['rank_supports']!=unary['domains']
                if is_strict:strict.append(row)
                cases.append({'cipher':list(cipher),'prior':prior,'unary_status':unary['status'],'pair_status':pair['status'],'strict':is_strict})
    save('cases.json',cases);save('strict_cases.json',strict)
    result={'status':'PASS','cases':len(cases),'unary_exclusions':unary_empty,'caps':caps,'strict_cases':len(strict),
            'strict_pair_exclusions':sum(x['pair']['status']=='INFEASIBLE_PAIR' for x in strict),'first_strict':strict[0] if strict else None,
            'scope':'Synthetic coverage of repeated tracked labels; no actual data.'}
    save('result.json',result)
    print(json.dumps(result))

if __name__=='__main__':main()
