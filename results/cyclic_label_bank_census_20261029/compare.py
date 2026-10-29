"""Compare closed output with exact historical paths supplied after sealing."""
import sys,json,collections

def load(path):
    rows=[]
    with open(path) as f:
        for line in f:
            x=json.loads(line)
            if x.get('type')=='footer': continue
            if x.get('type')=='packet':
                id,language,stage,trial=x['identity'].split('/')
                rows.extend(dict(r,id=id,language=language,stage=stage,trial=int(trial)) for r in x['runs'])
            else: rows.append(x)
    return rows

def key(r):
    if 'run' in r:
        i,j,s,y,n=r['run'];return (r['id'],r['language'],r['stage'],r['trial'],i,j,y-s,s,n)
    return (r['id'],r['language'],r['stage'],r['trial'],*r['pair'],r['offset'],r['start'],r['length'])

def compare(now,old):
    current={key(r):r for r in now}; historical={key(r):r for r in old}
    common=current.keys() & historical.keys(); counts=collections.Counter()
    for k in common:
        a,b=current[k],historical[k]
        for new,legacy in [('whole_visited','visited_whole'),('whole_bank','original_bank_whole'),('visited_only','visited_only'),('context_without_bank','context_without_bank'),('omission_obstruction','omission_obstruction'),('new_fixed_bank_suffix','new_map_suffix')]:
            if legacy in b: counts[new+'_compared']+=1;counts[new+'_different']+=a[new]!=b[legacy]
        for new,legacy in [('whole_bank','original_map_bank_survives'),('new_fixed_bank_suffix','new_map_bank_suffix'),('context_suffix','context_suffix'),('instant_raw_suffix','raw_suffix'),('first_bank_failure','first_bank_failure')]:
            if legacy in b: counts[new+'_216_compared']+=1;counts[new+'_216_different']+=a[new]!=b[legacy]
        if 'first_arrow_failure' in b:
            counts['arrow_216_compared']+=1; counts['arrow_216_different']+=(a['first_arrow_conflict'] or {}).get('at',a['length'])!=b['first_arrow_failure']
    return {'new_rows':len(now),'historical_rows':len(old),'new_unique':len(current),'historical_unique':len(historical),'common':len(common),'new_only':len(current.keys()-historical.keys()),'historical_only':len(historical.keys()-current.keys()),'predicates':dict(counts)}
if __name__=='__main__':
    result=compare(load(sys.argv[1]),load(sys.argv[2]));open(sys.argv[3],'w').write(json.dumps(result,indent=2)+'\n')
