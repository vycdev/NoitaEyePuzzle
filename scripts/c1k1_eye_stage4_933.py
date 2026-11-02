"""Step933 synthetic controls/screen. Never opens any Eye array file."""
from c1k1_eye_common933 import *
from c1k1_eye_models933 import encode,inverse,draw_key,MATRICES,PAIRS
from c1k1_eye_source933 import natural
from c1k1_eye_screen933 import analyze
def controls():
    checkpoint('stage4a_before_controls');started=time.monotonic();rows=[]
    assert read(R/'EYE_RECOUNT.json')['labels']=={'C1':'EYE_EMPTY','K1':'EYE_EMPTY'}
    assert sha(R/'SCREEN_PROTOCOL.json')==sha(F/'SCREEN_PROTOCOL.json')
    write(R/'STAGE4_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        protocol_sha256=sha(R/'STAGE4_PROTOCOL933.md'),screen_protocol_sha256=sha(R/'SCREEN_PROTOCOL.json'),
        pins={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'scripts/c1k1_eye_models933.py',ROOT/'scripts/c1k1_eye_screen933.py',ROOT/'scripts/c1k1_eye_source933.py',ROOT/'scripts/c1k1_eye_stage4_933.py']},
        seeds=dict(source=933010100,passage=933011100,key=933012100),measured=False,eye_array_access=False))
    for mi,model in enumerate(['M1','A3']):
        known=[]
        for i in range(6):
            pt=natural(98,933001000+mi*100+i)['plaintext']
            key=draw_key(model,random.Random(933002000+mi*100+i));ct=encode(model,key,pt)
            literal=inverse(model,key,ct,literal=True);algebra=inverse(model,key,ct)
            assert literal==algebra==pt and encode(model,key,literal)==ct
            known.append(dict(index=i,key=key,characters=1027,exact_literal_inverse=True,exact_algebraic_inverse=True,
                reencryption_exact=True,ciphertext_sha256=digest(ct),plaintext_sha256=digest(pt)))
        rng=random.Random(933003000+mi);pt=[[rng.randrange(27) for _ in range(12)] for _ in range(2)]
        domain=[]
        for naming in range(4):
            for setting in range(4):
                internal=[setting//3,setting%3] if model=='M1' else list(PAIRS[setting])
                domain.append(internal+[1,naming])
        agreements=[]
        for truth in [domain[0],domain[5],domain[15]]:
            ct=encode(model,truth,pt);sets=[]
            for literal in [True,False]:
                found=[]
                for key in domain:
                    text=inverse(model,key,ct,literal=literal)
                    if text is not None:
                        assert encode(model,key,text)==ct
                        found.append((key,digest(text)))
                sets.append(found)
            assert sets[0]==sets[1]
            agreements.append(dict(truth_key=truth,keys_checked=16,legal=len(sets[0]),complete_key_text_sets_agree=True))
        rows.append(dict(model=model,pass_controls=True,known_key=known,reduced_domain=agreements,
            internal_states=72 if model=='M1' else 840,full_named_keys=490032 if model=='M1' else 5717040))
    write(R/'STAGE4_CONTROLS.json',dict(pass_controls=True,rows=rows,seconds=time.monotonic()-started,eye_array_access=False))
    charge('stage4a_synthetic_forward_literal_algebraic_controls',time.monotonic()-started)
    checkpoint('stage4a_controls_complete',known_key_controls=12,reduced_domain_comparisons=6)
def screen():
    checkpoint('stage4b_before_synthetic_screen');started=time.monotonic()
    assert read(R/'STAGE4_CONTROLS.json')['pass_controls']
    freeze=read(R/'STAGE4_FREEZE.json')
    assert sha(R/'STAGE4_PROTOCOL933.md')==freeze['protocol_sha256']
    for p,h in freeze['pins'].items():assert sha(ROOT/p)==h
    details=[];compact=[]
    for model in ['M1','A3']:
        result=analyze(model,encode,draw_key)
        label='MAP_POOR' if result['adjacent_doubles'] or not result['strong_pair_hits'] else 'SCREEN_SURVIVES'
        result['label']=label;details.append(result)
        compact.append({k:v for k,v in result.items() if k!='rows'})
    write(G/'stage4_screen_details.json',dict(rows=details,eye_array_access=False))
    write(R/'STAGE4_SCREEN.json',dict(rows=compact,seconds=time.monotonic()-started,
        protocol_sha256=sha(R/'SCREEN_PROTOCOL.json'),admission_rule_sha256=sha(R/'STAGE4_PROTOCOL933.md'),
        details_sha256=sha(G/'stage4_screen_details.json'),eye_array_access=False))
    charge('stage4b_synthetic_screen',time.monotonic()-started)
    checkpoint('stage4b_complete',summaries=[dict(model=r['model'],label=r['label'],doubles=r['adjacent_doubles'],rich_pairs=r['strong_pair_hits']) for r in compact])
if __name__=='__main__':
    controls();screen()
