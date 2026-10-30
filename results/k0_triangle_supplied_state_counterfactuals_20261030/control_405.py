#!/usr/bin/env python3
"""Pre-pilot physical counterexample. No historical packet or corpus reads."""
import hashlib, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent
PRODUCER = pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon22_s2_late_returns_20261030/encoders.cjs')

def by_deck(deck, readers, actions, inputs, exclusion):
    deck = deck[:]; previous = None; out = []; paths = []
    spare = next(i for i in range(len(deck)) if i not in readers)
    for a in inputs:
        paths.append(deck[:]); temp = deck[:]
        if exclusion and previous is not None and previous in [temp[r] for r in readers]:
            i = temp.index(previous); temp[i],temp[spare] = temp[spare],temp[i]
        value = temp[readers[a]]; out.append(value); previous = value
        deck = [deck[p] for p in actions[a]]
    return out, paths

def by_positions(deck, readers, actions, inputs, exclusion):
    pos = [deck.index(face) for face in range(len(deck))]; previous = None; out = []; paths = []
    spare = min(set(range(len(deck))) - set(readers))
    for a in inputs:
        paths.append([pos.index(i) for i in range(len(pos))])
        site = readers[a]
        if exclusion and previous is not None and pos[previous] in readers and pos[previous] == site:
            site = spare
        value = pos.index(site); out.append(value); previous = value
        inverse = [actions[a].index(site) for site in range(len(pos))]
        pos = [inverse[p] for p in pos]
    return out, paths

def main():
    # A legal two-reader, one-spare key. Both plaintext letters are 0.
    deck=[0,1,2]; readers=[0,1]; actions=[[0,1,2],[1,0,2]]; inputs=[0,0]
    k0 = by_deck(deck,readers,actions,inputs,True)
    k0_ind = by_positions(deck,readers,actions,inputs,True)
    c00 = by_deck(deck,readers,actions,inputs,False)
    c00_ind = by_positions(deck,readers,actions,inputs,False)
    assert k0==k0_ind and c00==c00_ind
    assert k0==([0,2],[[0,1,2],[0,1,2]])
    assert c00==([0,0],[[0,1,2],[0,1,2]])
    assert k0[1]==c00[1] and k0[0]!=c00[0]
    text=PRODUCER.read_text()
    assert "k.id==='K0'?a:" in text and 'if(j>=0)faces[j]=s.D[spare]' in text
    result={'status':'PRECHECK_WARNING','reason':'specified 00 observer disables a guard that the producer K0 observer applies',
      'fixture':{'deck':deck,'readers':readers,'actions':actions,'plaintext':inputs,'spare':2},
      'producer_k0_output':k0[0], 'controlled_00_output':c00[0], 'common_persistent_paths':k0[1],
      'two_physical_representations_agree':True, 'producer_encoder_sha256':hashlib.sha256(text.encode()).hexdigest(),
      'pilot_opened':False,'historical_scientific_records_opened':False,
      'remaining_control_suite':'not implemented','historical_results':'not measured'}
    target=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'generated'/'control.json'
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__': main()
