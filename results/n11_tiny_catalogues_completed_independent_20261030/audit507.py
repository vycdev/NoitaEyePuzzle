"""Post-seal receipt linkage: original476 saved solver classes and fibre masses.
Uses the already-frozen historical-schema comparator, with no census changes.
"""
import argparse,json
from fractions import Fraction as Q
from pathlib import Path
from core507 import ROOT,compare,digest,dump,primary,scatter_decode
from run507 import check_seal,check_freeze,clock

def audit(census,comparison,dest,rebuild=False):
    check_seal();check_freeze();clock('receipt_linkage_before');dest.mkdir(parents=True,exist_ok=True)
    hist=Path('/Users/vycdev/code/NoitaEyePuzzle/results')
    old476=json.loads((hist/'ciphertext_only_n11_constraint_discovery_20261030/TINY_CONTROLS.json').read_text())
    old463=json.loads((hist/'ciphertext_only_n11_v5_pruning_20261030/TINY_CONTROLS.json').read_text())
    rows=[]
    for i,(p476,p463) in enumerate(zip(old476['rows'],old463['rows'])):
        tag=463000000+i;assert p476['tag']==p463['tag']==tag
        cat=json.loads((census/f'case{tag}.catalogue.json').read_text());packet=json.loads((census/f'case{tag}.packet.json').read_text());stats=json.loads((comparison/f'REFERENCE_STATS_{tag}.json').read_text())
        assert stats['sha256']==p476['reference']['sha256']==p463['v4']['sha256'],('original reference bytes',tag)
        path=hist/'ciphertext_only_n11_constraint_discovery_20261030/generated/solver'/f'tiny{tag}.output.json'
        assert digest(path)==p476['output_sha256'];saved=json.loads(path.read_text());assert saved['complete']
        assert len(saved['classes'])==len(p476['exact_fibres'])==cat['positive_classes']
        physical={r['plaintext']:r for r in cat['rows']};positive={};alltexts=set()
        import itertools
        pairs=list(itertools.combinations(range(packet['params']['n']),2))
        for text,fibre in zip(saved['classes'],p476['exact_fibres']):
            flat=''.join(map(str,text['plaintext']));assert flat not in alltexts;alltexts.add(flat)
            assert flat in physical and fibre['complete'] and Q(fibre['mass'])==Q(physical[flat]['key_mass'])
            assert fibre['effective_keys']==physical[flat]['effective_keys']
            assert Q(text['source'])==Q(physical[flat]['source'])
            key=text['key'];T=tuple(pairs.index(tuple(sorted(ps[0]))) for ps in key['pairs'])
            decoded=scatter_decode(packet,tuple(key['read']),tuple(key['S']),T)
            assert decoded==tuple(text['plaintext'])
            positive[flat]=Q(text['source'])*Q(fibre['mass'])
        assert alltexts=={r['plaintext'] for r in cat['rows'] if Q(r['source'])}
        z=sum(positive.values(),Q());posterior={t:w/z for t,w in positive.items()} if z else {}
        balls,centres,centre=primary({tuple(map(int,t)):w for t,w in posterior.items()},3,1)
        ref=json.loads((comparison/f'REFERENCE_{tag}.json').read_text())
        ref.update(positive={t:str(w) for t,w in positive.items()},posterior={t:str(w) for t,w in posterior.items()},selected_balls=[''.join(map(str,t)) for t in centres],centre=''.join(map(str,centre)) if centre is not None else None)
        outcome=compare(cat,ref);assert outcome['match'],('original476 scientific comparison',tag,outcome)
        assert p476['positive_set_match'] and p476['Fraction_posterior_match'] and p476['all_98_ball_centres_match']
        assert p463['positive_set_match'] and p463['Fraction_posterior_match'] and p463['selected_98_balls_match']
        dump(dest/f'ORIGINAL476_SCHEMA_{tag}.json',ref)
        rows.append(dict(tag=tag,original463_476_reference_byte_hash_match=True,original476_solver_output_hash_match=True,original476_positive_set_mass_source_posterior_centres_match=True,original476_fibre_key_counts_match=True,original476_physical_witness_replay=True,comparison=outcome))
    out=dict(status='PASS',cases=12,scientific=dict(rows=rows,all_original_receipt_links_match=True))
    if rebuild:assert out['scientific']==json.loads((ROOT/'HISTORICAL_LINKAGE.json').read_text())['scientific']
    else:dump(ROOT/'HISTORICAL_LINKAGE.json',out)
    dump(dest/'HISTORICAL_LINKAGE.json',out);clock('receipt_linkage_checkpoint',True);return out

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--rebuild',action='store_true');args=ap.parse_args()
    if args.rebuild:
        base=ROOT/'generated/empty_rebuild';out=audit(base/'census',base/'comparison',base/'linkage',True)
    else:out=audit(ROOT/'generated/census',ROOT/'generated/comparison',ROOT/'generated/linkage')
    print(json.dumps(out,indent=2))
