"""Regenerate the two frozen pilot scientific products in empty owned dirs."""
import json
import route477 as x
# Reproduction is outside the historical campaign clock; scientific code is frozen.
x.tick=lambda stage: None
x.prepare()
x.check_frozen()
for expected in json.loads((x.R/'PILOT_PROGRESS.json').read_text())['rows']:
    dest='manual_reproduce_'+str(expected['tag'])
    assert not (x.R/'generated'/dest).exists(), 'remove or rename the previous owned reproduction directory first'
    packet=x.case(expected['tag'],expected['n'],expected['null'])
    original=x.R/'generated'/('pilot_'+str(expected['tag']))/'packet.json'
    if original.exists():assert json.dumps(packet,sort_keys=True)==json.dumps(json.loads(original.read_text()),sort_keys=True)
    row=x.run(packet,dest);row['null']=expected['null'];x.same_science(expected,row)
    print(x.prose(row),flush=True)
    x.tick('manual_reproduce_complete_'+str(expected['tag']))
