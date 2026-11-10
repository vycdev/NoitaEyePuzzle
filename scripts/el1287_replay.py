"""Task-local independent receipts, score arithmetic and sampled native replay."""
from el1287_common import *
from el1287_run import unpacked
def run():
    clock('replay_before');proto=read(R/'PROTOCOL.json')
    for z in proto['code']:assert pin(ROOT/z['path'])==z
    for z in read(R/'PINS.json')['inputs']:assert pin(ROOT/z['path'])==z
    rows=read(G/'FRESH_INDEX.json');checks=[]
    for index in list(range(0,80,4))+list(range(80,480,40)):
        row=rows[index];data=read(ROOT/row['packet']['path']);s=data['solver'];ct=s['ciphertext'];pt=data['answer']['plaintext']
        assert pin(ROOT/row['packet']['path'])==row['packet']
        cs=unpacked(ROOT/row['candidates']['path']);got=candidates(ct);assert got==cs
        for arm,setting in proto['settings'].items():
            links=scored(cs,**setting);met,bits=metrics(ct,s['detected_windows'],links,pt)
            for k in met:assert met[k]==row['arms'][arm][k],(index,arm,k)
            for q in links:
                w0,w1=link_windows([q]);f=arrows(ct,w0);g=arrows(ct,w1)
                assert drift(f,g)[0]==q['drift']
                assert len(f)==q['k0'] and len(g)==q['k1']
                common=set(f)&set(g);agree=sum(f[x]==g[x] for x in common)
                assert len(common)==q['common'] and agree==q['agree']
                fall=lambda k:sum(math.log(N-j) for j in range(k))
                repeat=(w0['n']+w1['n']-2)*math.log(N-1)+2*math.log(N)-fall(len(f))-fall(len(g))
                prob=1-setting['d']/N
                score=repeat+agree*math.log(prob*N)+(len(common)-agree)*math.log((1-prob)*N/(N-1))
                assert abs(score-q['score'])<1e-10
            for target in (12,27):
                v=sum(random.Random(row['seed']+target*1000).sample(bits,target))/target if len(bits)>=target else None
                assert v==row['arms'][arm]['samples'][str(target)]
        checks.append(dict(stem=row['stem'],candidates=len(cs),score_arithmetic=True,detector_identical=True))
    # Packet roundtrip receipts are generated before scoring for every draw.
    assert len(rows)==480 and all(z['roundtrip']['characters']==1027 for z in rows)
    assert read(R/'STAGE0_ADJACENT.json')['passed']
    dump('REPLAY',dict(passed=True,packets=len(rows),roundtrip_characters=480*1027,sampled_native_replays=checks,frozen_pins_preserved=True,stage0=pin(R/'STAGE0.json'),one_two_adjacent_edits=pin(R/'STAGE0_ADJACENT.json'),eye_decoder=False,eye_key_fit=False))
    clock('replay_checkpoint',packets=len(rows),native_replays=len(checks))
if __name__=='__main__':run()
