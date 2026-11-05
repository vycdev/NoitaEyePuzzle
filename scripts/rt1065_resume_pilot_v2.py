from rt1065_campaign_v2 import *
clock('initial_pilot_resume_start')
rows=read(R/'PILOT_INPUT_SEAL1065.json')['cases'];calls=[]
ledger=[json.loads(s) for s in (G/'decode_calls.jsonl').read_text().splitlines()]
for row in rows:
    for kind in ['plant','null']:
        label=f'pilot_{kind}_{row["i"]}';old=[r for r in ledger if r['label']==label]
        if old:r=old[-1]
        elif kind=='plant' and row['i']==3:
            p=G/f'decode/{label}.json';write(p,dict(status='UNKNOWN_TIME_CAP',legal_keys=None,visits=None,text=[],unique_plaintext=False,first_key=None));r=dict(label=label,seconds=90,output=pin(p),legal_keys=None,status='UNKNOWN_TIME_CAP',input=row['plant'],domain=DOMAIN)
        else:
            obj,r=solve(read(ROOT/row[kind]['path'])['ciphertext'],label,cap=90)
        calls.append(dict(i=row['i'],kind=kind,call=r))
write(R/'PILOT_OUTPUT_SEAL1065.json',dict(calls=calls,all_outputs_sealed_before_answers=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),timeout='plant3cap90s, no retry or exclusion'))
evaluate('pilot')
