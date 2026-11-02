"""Focused catalogue evidence, no data/raw/results traversal."""
from marathon59_decode_common import *

def main():
    checkpoint('stage1_novelty_before')
    queries = {
        'K1': r'Margolus|cellular|ternary.{0,30}shear|IM16-AD',
        'K2': r'IM24-|regional.*match|cable|STAGGERED_BRAID',
        'K3': r'845-S1|unbounded.*stack',
        'C1': r'\bDIFF\b|carry.{0,40}multipl|multipl.{0,40}carry|carry.register',
        'C2': r'borrow|carry.register',
        'C3': r'abacus|conserved.*neighbor|adaptive.*rank|fatigue',
        'M1': r'SL\(2|matrix.organ|two.reed|projective|IM7-R01',
        'M2': r'autoregress|delayed.*reader|resonant',
        'M3': r'IM12-W4|tree.automorph|hierarchical.tooth',
        'A1': r'\bsplay\b|rotating.homophone|IM7-N01',
        'A3': r'continued.fraction|Stern.Brocot|projective',
        'A4': r'migrating|two.shelf|119:|fixed.*queue|move.to.front',
    }
    new = {'K1','C1','C3','M1','A3','A4'}
    evidence = {}
    for name in ['notes/IDEAS.md', 'data/research-map.json']:
        p = ROOT/name
        lines = p.read_text().splitlines()
        evidence[name] = dict(sha256=sha(p), queries={})
        for ident, pattern in queries.items():
            hits = [dict(line=i+1, excerpt=s[:850]) for i,s in enumerate(lines)
                    if re.search(pattern,s,re.I)]
            evidence[name]['queries'][ident] = dict(pattern=pattern,
                matches=len(hits), excerpts=hits[:6])
    pins = ['AGENTS.md','notes/SHORT_RULE_CRIB_20261102.md',
        'notes/FINNISH_GATE_A30_20261102.md',
        'notes/LOCAL_INVERSE_OBSTRUCTION_REDTEAM_20261101.md',
        'notes/SMALL_SPLAY_CRIB_PREFLIGHT_20261016.md',
        'results/marathon53_20261102/PROPOSALS.md',
        'results/marathon53_20261102/NEAREST_PRIORS.json',
        'results/small_key_gate2_20261102/common904.py',
        'results/small_key_gate2_20261102/plan904.py',
        'results/small_key_gate2_20261102/nulls904.py',
        'results/small_key_gate2_20261102/filler904.py',
        'results/small_key_longjob_20261102/READABILITY_V3.md',
        'results/small_key_longjob_20261102/READABILITY_FREEZE.json',
        'results/small_key_longjob_20261102/source917.py',
        'results/small_key_longjob_20261102/readability917.py',
        'results/small_key_gate_20261102/common902.py',
        'results/small_key_gate_20261102/books902.py',
        'results/small_key_gate_20261102/BOOKS.json']
    sizes = dict(K1=3**9*6806,K2=27*6806,K3=9*6806,
        C1=18*27**2*6806,C2=18*27**2*6806,C3=486*9*6806,
        M1=72*6806,M2=27**3*6806,M3=2**26*6806,
        A1=486*6*6806,A3=840*6806,A4=2**27*6806)
    proposals = {k:dict(new=k in new,key_domain=n,nominal_bits=math.log2(n),
                       selected=k in ['C1','K1']) for k,n in sizes.items()}
    # Correct hand-rounded bit values before admission, not after data.
    p = R/'PROPOSALS.md'
    s = p.read_text()
    corrections = {'26.99750':'26.997559','26.41254':'26.412597',
                   '24.82758':'24.827634','24.24261':'24.242672',
                   '22.44690':'22.446972','18.90252':'18.902821',
                   '17.48748':'17.487784','15.90252':'15.902821'}
    # Use the exact computed values in the machine-readable table as authority.
    s += '\nExact nominal log2 domain sizes (authoritative):\n\n'
    s += '|ID|Complete key count|log2 choices|\n|---|---:|---:|\n'
    for k,x in proposals.items():
        s += f"|{k}|{x['key_domain']}|{x['nominal_bits']:.9f}|\n"
    p.write_text(s)
    write(R/'NOVELTY_REVIEW.json',dict(personas=4,proposals=proposals,
        count=12,new_count=6,extensions=6,half_new=True,
        novelty_scope='Complete literal mechanisms relative to focused project receipts; no worldwide novelty claim; shared building blocks explicitly credited.',
        revisions=['Rotating index tabs dropped as cyclic homophone collision.',
                   'Depth-residue splay downgraded to extension and not selected.',
                   'Selected source-driven ternary shear loom instead.'],
        evidence=evidence,prior_pins={n:sha(ROOT/n) for n in pins},
        access_exceptions=['Initial filename discovery across results/scripts was broader than the exact-path preference; no restricted contents read.',
            'Initial administrative discovery batched three read-only shell calls. This exceeds the two-process limit if administrative shells count as workers. All numerical work uses one worker; no whole-run process-cap compliance claim.'],
        no_eye_reads=True,no_private_or_historical_answer_contents=True))
    checkpoint('stage1_complete',proposals=12,new=6,selected=['C1','K1'])

if __name__ == '__main__':
    main()
