"""Independent finite representation/framing controls, no corpus access."""
import hashlib
import itertools
import json
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(name, value):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,ensure_ascii=False,indent=2)
        f.write('\n')

paths = [Path(__file__), ROOT/'scripts/corpus.py', ROOT/'notes/HOMOPHONES.md',
         ROOT/'notes/INVESTIGATION_LOG.md', ROOT/'results/runic_tally_source_v1/synthetic_control.py',
         ROOT/'results/runic_tally_source_v1/STARTED.json', ROOT/'results/runic_tally_source_v1/COMPLETION.json',
         ROOT/'results/fractionation_padding_gate_v1/REPORT.json',
         ROOT/'results/fractionation_padding_gate_v1/SCOPE_ADDENDUM.json']
save('STATIC_STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),
    'pins':{p.relative_to(ROOT).as_posix():sha(p) for p in paths},
    'menu':'All125 base5 triples, all720 common orientation-label/slot permutations; direct3x8 group/rank validity. Literal pair-stream prefix and minimum post-transposition padding counterexamples. Source/documentation inspection only for observed83 cardinality; no actual values/books/raw/ninth/private input.',
    'expected_scope':'At most24 valid triples excludes only strict globally fixed direct row/rank packing against the already documented83 observed labels. Runic plaintext, homophones, other framings and general historical ciphers stay open.'})
save('STATIC_EXECUTION.json',{'utc':datetime.now(timezone.utc).isoformat()})

triples = list(itertools.product(range(5),repeat=3))
valid = [t for t in triples if t[0]<3 and 5*t[1]+t[2]<8]
if len(valid)!=24:
    raise ValueError('Direct coordinate cardinality')
settings = 0
for relabel in itertools.permutations(range(5)):
    for slots in itertools.permutations(range(3)):
        mapped = {tuple(relabel[t[j]] for j in slots) for t in triples}
        if len(mapped)!=125:
            raise ValueError('Nonbijective representation transform')
        count = sum(t[0]<3 and 5*t[1]+t[2]<8 for t in mapped)
        if count!=24:
            raise ValueError('Wrong transformed support count')
        settings += 1
if settings != 720:
    raise ValueError('Incomplete finite menu')

note = (ROOT/'notes/HOMOPHONES.md').read_text(encoding='utf-8-sig')
if 'first eight bodies (914 events, 83 labels)' not in note:
    raise ValueError('Published cardinality evidence changed')
physical_source = (ROOT/'scripts/corpus.py').read_text(encoding='utf-8-sig')
if '25 * digits[0] + 5 * digits[1] + digits[2]' not in physical_source:
    raise ValueError('Physical representation formula changed')

prefix = [0,1,2]
complete = prefix+[3,4,0]
if len(prefix)%2!=1 or len(complete)%2!=0:
    raise ValueError('Prefix boundary control')
padding = []
for m in range(1,101):
    stream = [i%5 for i in range(2*m)]
    p = (-len(stream))%3
    padded = stream+[4]*p
    n = len(padded)//3
    if len(padded)%3 or p not in [0,1,2]:
        raise ValueError('Minimum padding')
    if n%2 and (p!=1 or padded[-1]!=4):
        raise ValueError('Odd triple count signature')
    padding.append({'plaintext_units':m,'padding_digits':p,'visible_triples':n})
if padding[0] != {'plaintext_units':1,'padding_digits':1,'visible_triples':1}:
    raise ValueError('Odd padded-output counterexample')

save('STATIC_RESULT.json',{'status':'PASS_SCOPED_STATIC_GATES','previous_goal_turn':'PROGRESS',
    'runic_direct_coordinate':{'complete_triple_space':125,'strict_valid_triples':24,
        'common_bijective_transform_settings':720,'published_first_eight_distinct_labels':83,
        'decision':'SCOPED_EXCLUSION_BY_CARDINALITY',
        'proof':'Each proposed3x8 coordinate has exactly one valid triple. Common invertible label/slot transformations preserve24 possible emissions, which cannot account for83 observed distinct labels. Direction changes do not increase the emission alphabet.',
        'source':'MENOTA chapter18.3.13 supports paired row/rank coordinates. The3x8 table and base-five packing are proposed conventions, not historical facts about Noita.',
        'limits':'No direct rune ordering or allographs, nulls, extra homophones, state changes or different segmentation are covered. This does not exclude a runic plaintext encrypted by another mechanism.'},
    'carry_prefix_counterexample':{'prefix_digits':prefix,'complete_digits':complete,
        'decoded_coordinate_pairs':[complete[i:i+2] for i in range(0,len(complete),2)],
        'conclusion':'Odd prefix length is possible within a valid complete carried pair stream; first-eight parity cannot reject a nine-body carried stream without a justified boundary.'},
    'minimum_terminal_padding':{'fixed_filler':4,'cases':padding,
        'conclusion':'Packing a paired stream minimally into triples can produce an odd triple count. The lcm6 convention is only one variant. Under post-transposition constant terminal padding, odd triple counts force exactly one final filler digit.'},
    'representation_audit':'Source code reads physically grouped orientation triples as25*d0+5*d1+d2. The values are not created by ranking observed symbols. This reversible reading does not identify their intended cipher semantics.',
    'source_review_limits':['The Pigpen source attempt was not a runic branch/tent review and established no new Eye rule. Its PDF claim is limited to extracted text; an omitted diagram is not proof a key is absent.',
        'The producer rune toy control pins a prose plan but no separate source-hash/EXECUTION marker. Root pins its current bytes before independent finite checks.',
        'The rune toy checks group/rank indexing, not the proposed base5 Eye packing; the latter is checked independently here.'],
    'new_actual_input_access':False,'eye_solution':False})
print(json.dumps({'status':'PASS_SCOPED_STATIC_GATES','coordinate_settings':720,'padding_controls':100,'eye_solution':False}))
