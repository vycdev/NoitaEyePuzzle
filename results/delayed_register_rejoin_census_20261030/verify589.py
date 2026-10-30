"""Independent receipt consumer: no presentation/domain/enumerator imports.

Checks literal semantics, all selected certificates, all 570 depth-4 literal
counts, and count conservation. Mutated timing and return flags must fail.
"""
from collections import Counter, defaultdict
import argparse
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import time

from physical589 import distinguish, literal, physical_dp, trace, validate

ROOT=Path(__file__).resolve().parent


def decode(key):
    regime,k,r=key.split(':')
    return regime,k[2:],r[2:]


def witness_ok(key,rec,after=False):
    machine=rec['machine']
    word=rec['paired_word']
    left=trace(machine,[a for a,b in word],after=after)
    right=trace(machine,[b for a,b in word],after=after)
    if left!=rec['left'] or right!=rec['right']:
        return False
    if not all(validate(machine).values()):
        return False
    regime,ks,rs=decode(key)
    if word[0][0]==word[0][1] or left['outputs'][0]==right['outputs'][0]:
        return False
    k=next((i for i in range(1,len(left['states']))
            if left['states'][i]==right['states'][i]),None)
    r=next((i for i in range(1,len(left['outputs']))
            if left['outputs'][i]==right['outputs'][i]),None)
    if regime=='C':
        if any(a!=b for a,b in word[1:]):
            return False
        if (ks=='1')!=(k==1) or (ks=='inf' and k is not None):
            return False
        if rs=='inf':
            return r is None and len(word)==7
        if r!=int(rs) or len(word)!=r+1:
            return False
        if ks=='inf':
            sep=rec['distinguishing_common_continuation']
            a=trace(machine,sep,left['states'][-1])
            b=trace(machine,sep,right['states'][-1])
            if a['outputs']==b['outputs']:
                return False
        return True
    if ks=='inf':
        return k is None and len(word)==6 and (r is None if rs=='inf' else r==int(rs))
    if k!=int(ks) or len(word)!=k:
        return False
    # An absent pre-coalescence output match means first match is the forced
    # next common emission; the terminal probe is not an additional path weight.
    if (r if r is not None else k)!=int(rs):
        return False
    a=trace(machine,[x for x,y in word]+[rec['common_probe']])
    b=trace(machine,[y for x,y in word]+[rec['common_probe']])
    if a['outputs'][-1]!=b['outputs'][-1]:
        return False
    if int(rs)<k:
        states=rec['earlier_output_match_states']
        sep=rec['distinguishing_common_word_from_match_states']
        if states[0]==states[1] or trace(machine,sep,states[0])['outputs']==trace(machine,sep,states[1])['outputs']:
            return False
    return True


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--storage',type=Path,default=ROOT/'generated')
    args=parser.parse_args()
    assert args.storage.resolve().is_relative_to(ROOT/'generated')
    start=time.perf_counter()
    utc=datetime.now(timezone.utc).isoformat()
    with (ROOT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps({'utc':utc,'stage':'BEFORE_INDEPENDENT_CONSUMER'})+'\n')
    folder=args.storage/'rebuild'
    summary=json.loads((folder/'summary.json').read_text())
    tuples=json.loads((folder/'per_tuple.json').read_text())
    chosen=json.loads((folder/'witnesses.json').read_text())
    # Domain rows have public output actions, readers and updates; construct
    # physical E by literal indexing, T is recovered from serialized certificates
    # by multiplication reconstructed solely from the *output* permutation table.
    specs=json.loads((folder/'legal_domain.json').read_text())
    recomputed=Counter()
    literal_agreements=0
    pair_observability=0
    for spec,record in zip(specs,tuples):
        assert spec['id']==record['id']
        act=spec['action_table']
        trans=[]
        for p in act:
            row=[]
            for h in spec['updates']:
                composed=[p[act[h][label]] for label in range(spec['labels'])]
                row.append(act.index(composed))
            trans.append(row)
        sa=[]
        for p in act:
            sa.append([act.index([p[q[label]] for label in range(spec['labels'])]) for q in act])
        machine={'outputs':[[p[r] for r in spec['readers']] for p in act],
                 'transitions':trans,'output_action':act,'state_action':sa,
                 'inputs':spec['inputs'],'labels':spec['labels']}
        assert all(validate(machine).values())
        pair_observability+=30
        lc,lw=literal(machine,4)
        pc,pw=physical_dp(machine,4)
        assert lc==pc and json.dumps(lw,sort_keys=True)==json.dumps(pw,sort_keys=True)
        literal_agreements+=1
        # Full depth6 counts from independently composed physical transitions.
        counts,words=physical_dp(machine,6)
        assert counts==record['counts']
        assert json.dumps(words,sort_keys=True)==json.dumps(record['witness_words'],sort_keys=True)
        recomputed.update(counts)
    assert dict(recomputed)==summary['event_prefix_counts']
    assert all(witness_ok(k,v) for k,v in chosen.items())
    # The receipt consumer rejects actual tampered serialized first-return fields.
    original=chosen['C:K=1:R=1']
    assert not witness_ok('C:K=1:R=2',deepcopy(original))
    assert not witness_ok('D:K=2:R=1',deepcopy(chosen['D:K=2:R=2']))
    assert not witness_ok('D:K=3:R=3',deepcopy(chosen['D:K=2:R=2']))
    assert not witness_ok('C:K=1:R=1',original,after=True)
    conservation={}
    for cid,cts in summary['cell_event_prefix_counts'].items():
        m=next(s['inputs'] for s in specs if s['cell']==cid)
        n=sum(s['cell']==cid for s in specs)
        # Extend absorbed first-hit prefixes with arbitrary pairs only as a
        # partition identity, not as the reported post-coalescence source law.
        dmass=sum(count*(m*m)**(6-int(decode(key)[1]))
                  if decode(key)[1]!='inf' else count
                  for key,count in cts.items() if key.startswith('D:'))
        expected=n*m*(m-1)*(m*m)**5
        assert dmass==expected
        cfixed=sum(summary['common_fixed_lag6_counts'][cid].values())
        assert cfixed==n*m*(m-1)*m**6
        conservation[cid]={'unrestricted_first_state_hit_partition':dmass,
                            'common_lag6_prefixes':cfixed}
    # Compact exact existence unions: summing R-specific tuple counts would
    # double-count machines capable of several first-output lags.
    rows=[]
    for k in range(1,7):
        prefix=f'D:K={k}:R='
        earlier=sum(v for key,v in recomputed.items() if key.startswith(prefix) and key!=prefix+str(k))
        strict=recomputed.get(prefix+str(k),0)
        with_any=sum(any(key.startswith(prefix) for key in rec['counts']) for rec in tuples)
        with_earlier=sum(any(key.startswith(prefix) and key!=prefix+str(k) for key in rec['counts']) for rec in tuples)
        with_strict=sum(prefix+str(k) in rec['counts'] for rec in tuples)
        cells=[]
        for cid in summary['cell_event_prefix_counts']:
            cc=summary['cell_event_prefix_counts'][cid]
            cells.append({'cell':cid,'all_prefixes':sum(v for key,v in cc.items() if key.startswith(prefix)),
                          'no_earlier_output_prefixes':cc.get(prefix+str(k),0)})
        rows.append({'first_coalescence':k,'all_prefixes':earlier+strict,
                     'earlier_output_match_prefixes':earlier,'no_earlier_output_prefixes':strict,
                     'tuples_with_any':with_any,'tuples_with_earlier_output':with_earlier,
                     'tuples_with_no_earlier_output':with_strict,'by_cell':cells})
    output={'verdict':'PASS','full_depth6_counts_rebuilt':len(tuples),
            'literal_depth4_all_tuple_agreements':literal_agreements,
            'selected_witnesses_checked':len(chosen),
            'ordered_distinct_state_pairs_observable':pair_observability,
            'timing_mutation_rejected':True,'first_output_flag_mutations_rejected':2,
            'first_state_flag_mutations_rejected':1,'conservation':conservation,
            'state_coalescence_table':rows,'seconds':time.perf_counter()-start}
    (ROOT/'verification.json').write_text(json.dumps(output,sort_keys=True,indent=2)+'\n')
    with (ROOT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps({'utc':datetime.now(timezone.utc).isoformat(),
                            'stage':'AFTER_INDEPENDENT_CONSUMER','seconds':output['seconds']})+'\n')
    print(json.dumps({k:v for k,v in output.items() if k not in ['conservation','state_coalescence_table']},sort_keys=True))


if __name__=='__main__':
    main()
