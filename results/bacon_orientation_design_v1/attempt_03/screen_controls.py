"""Synthetic validation of a narrowly specified Bacon biliteral screen."""
import itertools,json,random,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent/'synthetic_result.json'
ALPHA='ABCDEFGHIKLMNOPQRSTVWXYZ'  # I/J and U/V are combined: 24 entries.
MAPS=[m for m in itertools.product((0,1),repeat=5) if len(set(m))==2]
DIRECTIONS=(False,True)
PHASES=tuple(range(5))
BODY_LABEL_COUNTS=(114,114,114,114,114,114,115,115) # 914 labels, 8 bodies.

def to_bits(value):
    if not 0<=value<24: raise ValueError(value)
    return tuple((value>>(4-i))&1 for i in range(5))
def from_bits(bits):
    if len(bits)!=5 or any(b not in (0,1) for b in bits):raise ValueError(bits)
    value=0
    for b in bits:value=(value<<1)|b
    if value>=24:raise ValueError(('unused Bacon code',value))
    return value

def framing_fast(digits,mapping,reverse,phase):
    ds=digits[::-1] if reverse else digits
    bits=tuple(mapping[d] for d in ds)
    count=(len(bits)-phase)//5
    if count<=0:return False
    end=phase+5*count
    for start in range(phase,end,5):
        value=0
        for bit in bits[start:start+5]:value=(value<<1)|bit
        if value>=24:return False
    return True

def framing_literal(digits,mapping,reverse,phase):
    ordered=list(reversed(digits)) if reverse else list(digits)
    bittext=''.join('1' if mapping[d]==1 else '0' for d in ordered)
    groups=[bittext[i:i+5] for i in range(phase,len(bittext)-4,5)]
    if not groups:return False
    return all(int(group,2) in range(24) for group in groups)

def labels_to_digits(labels):
    return [d for c in labels for d in (c//25,(c//5)%5,c%5)]
def digits_to_labels(digits):
    if len(digits)%3:raise ValueError('incomplete trigram')
    return [25*a+5*b+c for a,b,c in zip(digits[::3],digits[1::3],digits[2::3])]
def carrier(mapping,seed):
    rng=random.Random(seed); preimages={bit:[d for d in range(5) if mapping[d]==bit] for bit in (0,1)}
    if min(map(len,preimages.values()))<2:raise ValueError('control map must have multiple digits per class')
    bodies=[]; within=[]
    for n in BODY_LABEL_COUNTS:
        nd=3*n; payload_bits=340 # 68 letters, phase 1, then a partial tail is ignored.
        if nd<1+payload_bits:raise ValueError('body too small')
        bits=[b for _ in range(68) for b in to_bits(rng.randrange(24))]
        middle=[rng.choice(preimages[b]) for b in bits]
        within.extend(middle)
        raw=[rng.randrange(5)]+middle+[rng.randrange(5) for _ in range(nd-1-payload_bits)]
        bodies.append(digits_to_labels(raw))
    return bodies,within

def planted_screen(bodies,mapping):
    return [any(framing_fast(labels_to_digits(body),mapping,rev,phase)
                for rev in DIRECTIONS for phase in PHASES) for body in bodies]

def screen_all_maps(bodies):
    survivors=[]; checks=0
    for mapping in MAPS:
        body_frames=[]
        for body in bodies:
            ds=labels_to_digits(body); choices=[]
            for rev in DIRECTIONS:
                for phase in PHASES:
                    checks+=1
                    if framing_fast(ds,mapping,rev,phase):choices.append([rev,phase])
            body_frames.append(choices)
        if all(body_frames):survivors.append(list(mapping))
    return survivors,checks
def main():
    if sys.flags.optimize:raise RuntimeError('optimized mode forbidden')
    if len(MAPS)!=30:raise RuntimeError('expected exactly 30 nonconstant binary maps')
    # Every member of the fixed Bacon table round-trips; unused patterns reject.
    if len(ALPHA)!=24 or len(set(ALPHA))!=24:raise RuntimeError('fixed Bacon alphabet table must have 24 unique entries')
    for value in range(24):
        letter=ALPHA[value]
        encoded=ALPHA.index(letter)
        if from_bits(to_bits(value))!=value or encoded!=value or ALPHA[from_bits(to_bits(encoded))]!=letter:raise RuntimeError(('letter/code roundtrip',letter,value))
    for value in range(24,32):
        try:from_bits(tuple((value>>(4-i))&1 for i in range(5)))
        except ValueError:pass
        else:raise RuntimeError(('unused code accepted',value))
    # Exhaustive tiny digit streams (all 5^0..5^5) for all 30 maps x10 frames.
    tiny_digit_checks=0
    for mapping in MAPS:
        for n in range(6):
            for ds in itertools.product(range(5),repeat=n):
                for rev in DIRECTIONS:
                    for phase in PHASES:
                        if framing_fast(ds,mapping,rev,phase)!=framing_literal(ds,mapping,rev,phase):
                            raise RuntimeError(('tiny digit oracle mismatch',mapping,ds,rev,phase))
                        tiny_digit_checks+=1
    # Exhaustive binary payloads through two full groups, embedded using the
    # least digit in each class; compare a separate text-group oracle.
    tiny_binary_checks=0
    for mapping in MAPS:
        representatives=[next(d for d in range(5) if mapping[d]==bit) for bit in (0,1)]
        for n in range(11):
            for bits in itertools.product((0,1),repeat=n):
                ds=[representatives[b] for b in bits]
                for rev in DIRECTIONS:
                    for phase in PHASES:
                        if framing_fast(ds,mapping,rev,phase)!=framing_literal(ds,mapping,rev,phase):
                            raise RuntimeError(('tiny binary oracle mismatch',mapping,bits,rev,phase))
                        tiny_binary_checks+=1
    planted=[]
    for mapping,seed in (((0,0,1,1,0),7101),((1,0,1,0,0),7102)):
        bodies,chosen_digits=carrier(mapping,seed)
        ok=planted_screen(bodies,mapping)
        survivors,full_checks=screen_all_maps(bodies)
        if list(mapping) not in survivors:raise RuntimeError(('true map absent',mapping))
        if len(bodies)!=8 or sum(map(len,bodies))!=914 or not all(ok):
            raise RuntimeError(('planted full-size false negative',mapping,ok))
        counts=[sum(d==x for d in chosen_digits) for x in range(5)]
        if sum(counts)!=2720 or len(set(counts))<4:
            raise RuntimeError(('within-class randomization not exercised',counts))
        planted.append({'seed':seed,'map':[list(mapping)],'body_label_counts':list(BODY_LABEL_COUNTS),
          'screen_body_passes':sum(ok),'screen_settings_per_body':10,'message_codes':68*8,
          'selected_digit_histogram':counts,'same_map_all_bodies_survive':True,'full_menu_framing_checks':full_checks,'surviving_maps':survivors,'surviving_map_count':len(survivors)})
    result={'status':'PASS','binary_maps':len(MAPS),'framing_settings_per_body':10,
      'fixed_table_letters':24,'roundtrip_codes':24,'rejected_unused_codes':8,
      'tiny_exhaustive_digit_checks':tiny_digit_checks,'tiny_exhaustive_binary_checks':tiny_binary_checks,
      'planted_full_size_controls':planted,
      'screen_definition':'For each nonconstant map {0..4}->{0,1}, every body independently chooses any of 2 whole-stream directions x 5 phases. Ignore partial leading/trailing bits; require at least one complete five-bit group and every complete value in fixed Bacon codes 0..23. A common map survives iff each of 8 bodies has some framing; per-body choices are intentionally more permissive than a global framing.',
      'scope':'Synthetic controls only; no Eye input or corpus read.'}
    with OUT.open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()


