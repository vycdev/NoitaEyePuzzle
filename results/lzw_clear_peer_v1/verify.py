"""Independent interval proof for single CLEAR labels versus repeated adjacent pairs."""
from __future__ import annotations
import itertools, json
import hashlib
from pathlib import Path

OUT = Path(__file__).resolve().parent

def direct_compatible(seq, clear):
    """True iff deleting every clear symbol leaves no repeated adjacent pair.

    This models one global CLEAR symbol: each occurrence splits retained runs.
    """
    for run in ''.join(seq).split(clear):
        if len(run) < 2:
            continue
        pairs = {run[i:i+2] for i in range(len(run)-1)}
        if len(pairs) != len(run)-1:
            return False
        if len(pairs) != len(run)-1:
            return False
    return True

def interval_compatible(seq, clear):
    """Pairwise interval criterion; endpoints count as possible CLEAR locations."""
    pairs = {}
    for i in range(len(seq)-1):
        pairs.setdefault(seq[i:i+2], []).append(i)
    for positions in pairs.values():
        for i, j in zip(positions, positions[1:]):
            if clear not in seq[i:j+2]:
                return False
    return True

def exhaustive_equivalence():
    # Exhaust all ternary sequences through length 8; explicitly includes overlaps.
    checked = 0
    for n in range(1, 9):
        for tup in itertools.product('abc', repeat=n):
            seq = ''.join(tup)
            for clear in 'abc':
                a, b = direct_compatible(seq, clear), interval_compatible(seq, clear)
                if a != b:
                    raise AssertionError((seq, clear, a, b))
                checked += 1
    return checked

def intervals_for(seq):
    """Return repeated-pair windows [i,j+1], using consecutive pair repeats."""
    pairs = {}
    for i in range(len(seq)-1):
        pairs.setdefault(tuple(seq[i:i+2]), []).append(i)
    return [dict(pair=p, first=i, repeat=j, lo=i, hi=j+1,
                 labels=sorted(set(seq[i:j+2])))
            for p, pos in pairs.items() for i, j in zip(pos, pos[1:])]

def get_bodies(data):
    """Read only the declared body_rows payload; accept row text/symbol arrays."""
    rows = data['body_rows']
    out = []
    if isinstance(rows, dict):
        iterator = rows.items()
    else:
        iterator = enumerate(rows)
    for key, row in iterator:
        if isinstance(row, list) and len(row)==2 and isinstance(row[0],str) and isinstance(row[1],list):
            key, seq = row[0], row[1]
        elif isinstance(row, str):
            seq = list(row)
        elif isinstance(row, list):
            seq = row
        elif isinstance(row, dict):
            val = next((row[k] for k in ('symbols','tokens','body','text','data')
                        if k in row and isinstance(row[k], (str,list))), None)
            if val is None:
                raise ValueError(f'No body sequence in body_rows entry {key!r}')
            seq = list(val) if isinstance(val, str) else val
        else:
            raise ValueError(f'Unsupported body_rows entry {key!r}')
        if not all(isinstance(x, (int,str)) for x in seq):
            raise ValueError(f'Non-atomic label in body_rows entry {key!r}')
        out.append((str(key), seq))
    return out

def minimum_empty_certificate(intervals, menu):
    """Exact minimum windows whose label-set intersection misses the menu."""
    universe = set(menu)
    # Each selected window rules out menu labels absent from its inclusive interval.
    indexed_covers = [(i, universe - set(w['labels'])) for i,w in enumerate(intervals)]
    indexed_covers = [(i,c) for i,c in indexed_covers if c]
    covers = [c for _,c in indexed_covers]
    if set().union(*covers) != universe:
        return None
    # Branch on an uncovered label; choose a window covering it. Exact cardinality search.
    by_label = {x:[i for i,c in enumerate(covers) if x in c] for x in universe}
    for limit in range(1, len(covers)+1):
        chosen=[]
        def search(covered, start_depth):
            if covered == universe: return list(chosen)
            if len(chosen) >= limit: return None
            missing = universe-covered
            x = min(missing, key=lambda z: sum(bool(covers[i]-covered) for i in by_label[z]))
            opts = sorted(by_label[x], key=lambda i: len(covers[i]-covered), reverse=True)
            for i in opts:
                if not covers[i]-covered: continue
                chosen.append(i)
                ans=search(covered|covers[i], start_depth+1)
                if ans is not None: return ans
                chosen.pop()
            return None
        result=search(set(),0)
        if result is not None:
            return [intervals[indexed_covers[i][0]] for i in result]
    return None

def analyze_actual(data):
    menu=list(range(83))
    bodies=get_bodies(data)
    per_direction={}
    all_windows=[]
    for direction in ('forward','reverse'):
        windows=[]
        for body, seq0 in bodies:
            seq=seq0 if direction=='forward' else list(reversed(seq0))
            for w in intervals_for(seq):
                w.update(body=body,direction=direction)
                windows.append(w)
        intersection=set(menu)
        for w in windows: intersection &= set(w['labels'])
        verdict=not intersection
        cert=minimum_empty_certificate(windows,menu) if verdict else None
        per_direction[direction]={'window_count':len(windows),'candidate_intersection':sorted(intersection),
            'verdict':'ALL_83_EXCLUDED' if verdict else 'CANDIDATES_REMAIN',
            'minimum_empty_intersection_certificate':cert,
            'window_records':windows}
        all_windows.extend(windows)
    return {'menu':menu,'body_count':len(bodies),'body_names':[n for n,_ in bodies],
            'hypothesis':'A single CLEAR label can only survive if it appears in every inclusive window spanning consecutive repeats of a directed adjacent pair; this is equivalent to splitting retained runs at CLEAR and requiring within-run adjacent-pair uniqueness.',
            'settings':{'directions':['forward','reverse'],'hidden_initial_codes':[0,1],
                        'hidden_initial_codes_do_not_change_pair_predicate':True},
            'directions':per_direction}

if __name__ == '__main__':
    checked = exhaustive_equivalence()
    (OUT/'SYNTHETIC_RESULT.json').write_text(json.dumps({
        'status':'PASS', 'alphabet':'abc', 'max_length':8,
        'sequences_and_candidates_checked':checked,
        'predicate':'direct split into retained runs equals CLEAR-label-in-every-consecutive-repeat-window',
        'overlap_cases_included':True,
        'endpoint_cases_included':True,
    }, indent=2)+'\n', encoding='utf-8')
    print('synthetic-equivalence PASS', checked)
    source_path=Path(__file__).resolve()
    expected='f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
    input_path=OUT.parents[1]/'scratch'/'luna_first_eight_input_v1.json'
    raw=input_path.read_bytes()
    observed=hashlib.sha256(raw).hexdigest()
    if observed != expected:
        (OUT/'EXECUTION_v2.json').write_text(json.dumps({
            'status':'HASH_MISMATCH','expected_sha256':expected,'observed_sha256':observed,
            'source_sha256':hashlib.sha256(source_path.read_bytes()).hexdigest()},indent=2)+'\n',encoding='utf-8')
        raise SystemExit('input hash mismatch')
    data=json.loads(raw)
    result=analyze_actual(data)
    result.update({'status':'COMPLETE','input_sha256':observed,
                   'source_sha256':hashlib.sha256(source_path.read_bytes()).hexdigest(),
                   'synthetic_checks':checked})
    (OUT/'RESULT_v2.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    (OUT/'EXECUTION_v2.json').write_text(json.dumps({'status':'COMPLETE',
        'input_sha256':observed,'source_sha256':hashlib.sha256(source_path.read_bytes()).hexdigest(),
        'result':'RESULT_v2.json'},indent=2)+'\n',encoding='utf-8')
    print('actual interval analysis COMPLETE')
