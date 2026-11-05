"""Independent complete-domain verification and every emitted witness replay."""
from m82_1061_deck import *
import m82_1061_oracle as oracle
def parse_packet(p):
    vals=list(map(int,Path(p).read_text().split()));at=1;out=[]
    for _ in range(vals[0]):n=vals[at];at+=1;out.append(vals[at:at+n]);at+=n
    assert at==len(vals);return out
def check_call(call):
    cipher=parse_packet(ROOT/call['input']['path']);packet=(ROOT/call['input']['path']).read_text()
    cmd=[str(G/'independent'),str(DECKS.index(call['model'])),str(call['n']),str(call['a'])]
    tick=time.monotonic();r=subprocess.run(cmd,input=packet,capture_output=True,text=True,timeout=60,check=True)
    op=G/f"outputs/independent_{call['label']}.json";op.write_text(r.stdout);out=json.loads(r.stdout)
    primary=read(ROOT/call['output']['path']);assert out['keys']==primary['keys']
    assert out['whole_keys']==canonical_domain(call['model'],call['n'],call['a'])
    chars=0
    for w in primary['witnesses']:
        assert oracle.literal_decode(call['model'],w['key'],cipher,call['n'],call['a'])==w['plaintext']
        assert oracle.replay(call['model'],w['key'],w['plaintext'],call['n'],call['a'])==cipher
        chars+=sum(map(len,cipher))
    rec=dict(label=call['label'],primary_output=call['output'],output=pin(op),whole_keys=out['whole_keys'],
             emitted_witnesses=len(primary['keys']),reencrypted_characters=chars,wall_seconds=time.monotonic()-tick)
    with (G/'independent_calls.jsonl').open('a') as f:f.write(json.dumps(rec,sort_keys=True)+'\n')
    return rec
def main():
    clock('stage4_before_independent_build')
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/m82_1061_independent.cpp'),'-o',str(G/'independent')],check=True)
    calls=[json.loads(s) for s in (G/'calls.jsonl').read_text().splitlines()]
    prior=G/'independent_calls.jsonl'
    seen={json.loads(s)['label'] for s in prior.read_text().splitlines()} if prior.exists() else set()
    chosen=[c for c in calls if c['label'] not in seen and not c['fault'] and not c['supplied_key'] and not c['label'].startswith('tiny2_')]
    records=[]
    for call in chosen:records.append(check_call(call))
    target='INDEPENDENT_GATE1061.json' if (R/'INDEPENDENT_BUILD1061.json').exists() else 'INDEPENDENT_BUILD1061.json'
    write(R/target,dict(status='PASS',source=pin(ROOT/'scripts/m82_1061_independent.cpp'),
        binary=pin(G/'independent'),checker=pin(Path(__file__)),calls=len(records),whole_key_visits=sum(r['whole_keys'] for r in records),
        emitted_witnesses=sum(r['emitted_witnesses'] for r in records),reencrypted_characters=sum(r['reencrypted_characters'] for r in records),
        scope='Separate literal whole-deck forward-chart census with complete-table canonicalisation. Only previously unchecked ordinary whole-domain calls are run; repairedFOLD4 duplicate sets are replayed in closeout,not needed for admission.'))
    clock('stage4_independent_ready',calls=len(records))
if __name__=='__main__':main()
