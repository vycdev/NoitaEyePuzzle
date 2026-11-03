"""Frozen eight-layout menu. Layouts change deck entries, never sites or actions."""
from deck960_common import *

IDS = ['ROW_MAJOR','COL5_WORD','COL7_ASC','KEYCOL6','REVERSE6','BOUST6','PILE_DEAL','KEYWORD_FIRST']

def parameters(name):
    if name == 'KEYCOL6':
        return list(itertools.product(range(6),repeat=2))
    if name == 'PILE_DEAL':
        return [(p,) for p in (3,4,5,7)]
    if name == 'KEYWORD_FIRST':
        return [(a,b,d) for a,b in itertools.product(range(6),repeat=2) for d in (0,1)]
    return [()]

def base(word, m=1, o=0, N=83):
    return [(m*x+o)%N for c in sorted(range(6),key=lambda c:(word[c],c)) for x in range(c,N,6)]

def route(name, word, q=(), N=83):
    columns = sorted(range(6),key=lambda c:(word[c],c))
    if name == 'ROW_MAJOR':
        out = list(range(N))
    elif name == 'COL5_WORD':
        out = [x for c in sorted(range(5),key=lambda c:(word[c],c)) for x in range(c,N,5)]
    elif name == 'COL7_ASC':
        out = [x for c in range(7) for x in range(c,N,7)]
    elif name == 'KEYCOL6':
        # Two-symbol keyword from the six column marks, cyclically repeated.
        out = [x for c in sorted(range(6),key=lambda c:(q[c%2],c)) for x in range(c,N,6)]
    elif name == 'REVERSE6':
        out = [x for c in columns for x in range(c,N,6)][::-1]
    elif name == 'BOUST6':
        fill = []
        for row in range((N+5)//6):
            line = list(range(6*row,min(6*row+6,N)))
            fill.extend(line[::-1] if row%2 else line)
        out = [fill[x] for c in columns for x in range(c,N,6)]
    elif name == 'PILE_DEAL':
        # Deal cyclically, pushing each new card onto its pile, stack piles left-first.
        p = q[0]
        out = [x for c in range(p) for x in list(range(c,N,p))[::-1]]
    elif name == 'KEYWORD_FIRST':
        # Mix by two six-column marks, then the unused faces ascending/descending.
        prefix = [x for c in q[:2] for x in range(c,N,6)]
        tail = list(range(N))[::1 if q[2]==0 else -1]
        out = list(dict.fromkeys(prefix+tail))
    else:
        raise ValueError(name)
    assert sorted(out)==list(range(N))
    return out

def deck(name, word, q=(), m=1, o=0, N=83):
    return [(m*x+o)%N for x in route(name,word,q,N)]

def renaming(before, after):
    assert sorted(before)==sorted(after)==list(range(len(before)))
    h = [None]*len(before)
    for a,b in zip(before,after):
        h[a] = b
    return h

def freeze():
    clock('stage1_menu_before')
    assert not (R/'DECK_MENU.json').exists(), 'MENU_ALREADY_FROZEN'
    rationale = {
        'ROW_MAJOR': '923-U1: keep the affine face sequence in ordinary row-major order, omitting the keyword column readout.',
        'COL5_WORD': 'A designer may choose five rather than six columns, ordered by the first five existing word symbols.',
        'COL7_ASC': 'Seven plain columns give a familiar alternate rectangular deal without another secret keyword.',
        'KEYCOL6': 'Order six columns by a cyclic two-symbol keyword over the six column marks, stable on ties.',
        'REVERSE6': 'Read the usual keyword column deck from the other end.',
        'BOUST6': 'Fill successive six-column rows in alternating directions, then use the usual keyword column order.',
        'PILE_DEAL': 'Deal cyclically into 3,4,5 or7 piles, push to each pile top, and stack piles from left to right.',
        'KEYWORD_FIRST': 'Two six-column marks identify face progressions to put first; append unused faces forward or backward.'}
    rows = []
    for name in IDS:
        n = len(parameters(name))
        rows.append(dict(id=name,rationale=rationale[name],raw_extra_parameters=n,extra_bits=math.log2(n),bits_including_eight_way_menu=3+math.log2(n),prediction='DECK_SAME_AS_NAMING: actions inspect positions and plaintext history only; induced naming may depend on the existing six-symbol rule word.',parameter_domain=[list(q) for q in parameters(name)],affine='retain every multiplier1..82 and offset0..82',layout_function='scripts/deck960_layouts.py:route'))
    spec = dict(stage=1,created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),frozen_before_any_new_packet=True,alphabets=[27,30],rules=RULES,layouts=rows,cell_count=48,max_extra_bits_including_menu=max(x['bits_including_eight_way_menu'] for x in rows),base='six-column stable sort by(word[j],j), affine face labels',proof_assumptions=['83 distinct face values','fixed positional read bank floor(83*a/A)','three-symbol history sum reader','emit then advance; delayed plaintext-indexed positional actions','layout changes initial deck entries only; does not move read sites, move action supports, or choose actions from face values'],classification='DECK_SAME_AS_NAMING iff initial deck change conjugates through a single output-face bijection at fixed complete key; key-dependent naming is explicitly correlated, not an independent951 menu',stop_rule='If every cell is DECK_SAME_AS_NAMING, label ALL_SAME_AS_NAMING and stop before Stages2-4; no second-tier numerical menu is authorized on this branch.',checks=dict(seedbase=960100000,small_words='all64 words over{0,1}',small_packets='all128 binary plaintext bodies of length7, at83cards, each layout parameter, each rule and both A27/A30',full_size='one fresh uniformly sampled1027-character nine-body packet per word/layout/rule/alphabet; all64 reduced words; seeds960100000+10000*alphabet_index+100*rule_index+word_index',affine_tests='identity plus two fresh nonidentity affine keys per complete cell/parameter at a separate full-word key',all_pair_layout_bijections=True,prior951='exact finite KM,CT,G5 membership audit at identical rule word; distinguish raw output-map overlap from coverage of an entire correlated affine family',faults=['wrong bijection direction','wrong initial deck order','shifted read bank in one model']),scripts_sha256=sha(Path(__file__)))
    write(R/'DECK_MENU.json',spec)
    write(R/'MENU_SEAL.json',dict(sha256=sha(R/'DECK_MENU.json'),created_utc=spec['created_utc'],before_any_new_packet=True))
    clock('stage1_menu_checkpoint',cells=48)

if __name__=='__main__':
    freeze()
