"""Continue the final frozen item without repeating any consumed call."""
from er1087_replay import *
def main():
    name='MATRIX9_EN32';row=next(r for r in read(R/'REPLAY_INPUT_FREEZE1087.json')['items'] if r['model']==name)
    prior={c['label']:c for c in map(json.loads,(G/'calls.jsonl').read_text().splitlines())}
    write(R/'REFERENCE_INCOMPLETE1087.json',dict(item=name,discovery='The frozen gate_owner reference itself has two UNRESOLVED_TIME calls, including an18-witness partial set. No complete historical class sets exist for those two sealed outputs. The earlier reference-COMPLETE assertion stopped before any call on plant2. Completed independent calls are reused byte-for-byte; no Eye or capped plant is rerun.',reference_outputs=[dict(label=c['label'],status=read(pinned(c['output']))['status'],output=c['output']) for c in row['calls'] if read(pinned(c['output']))['status']!='COMPLETE'],rule='Complete references require exact sets after new exhaustion. Partial references allow only witness/subset checks and never agreement. Any own cap or reference cap makes the item REPLAY_CAPPED.'))
    clock('stage1_resume_reference_prefixes',item=name)
    records=[];cts=[];characters=0;verdict='REPLAY_AGREES';reused=0
    for call in row['calls']:
        ct,n,A=decode_input(call,1083,'MATRIX9');cts.append((call['label'],ct))
        expected=read(pinned(call['output']));refcomplete=expected['status']=='COMPLETE';label=f'replay_{name}_{call["label"]}_MATRIX9'
        if label in prior:
            own=prior[label];assert sha(ROOT/own['output']['path'])==own['output']['sha256'];obj=read(ROOT/own['output']['path']);reused+=1
        else:obj,own=solve(table('MATRIX9',n,A),ct,label,300)
        T=table('MATRIX9',n,A);characters+=recount(T,ct,obj)
        for w in expected['witnesses']:assert encrypt(T,w['key'],w['text'],w['naming'])==ct
        actual={tuple(w['flat']) for w in obj['witnesses']};reference=old_classes(expected);complete=obj['status']=='COMPLETE'
        bad=(refcomplete and bool(actual-reference)) or (complete and bool(reference-actual))
        if bad:
            verdict='REPLAY_DISAGREES';write(R/'EXACT_DIFFERENCE1087.json',dict(item=name,label=call['label'],reference_complete=refcomplete,new_complete=complete,missing=[list(x) for x in sorted(reference-actual)] if complete else [],extra=[list(x) for x in sorted(actual-reference)] if refcomplete else []))
        elif not refcomplete or not complete:verdict='REPLAY_CAPPED'
        records.append(dict(label=call['label'],reference_input=call['input'],reference_output=call['output'],reference_status=expected['status'],reference_complete=refcomplete,expected_classes=len(reference),actual_classes=len(actual),components=[own],complete=complete and refcomplete,new_exhausted=complete,reused=label in prior))
        if bad:break
    certificates=[]
    if verdict!='REPLAY_DISAGREES':
        with slot():certificates=check_certificates(row,cts)
    result=dict(item=name,step=1083,verdict=verdict,calls=records,certificates=certificates,forward_characters=characters,reused_calls=reused,reference_limit=pin(R/'REFERENCE_INCOMPLETE1087.json'))
    write(R/f'REPLAY_{name}1087.json',result)
    summary=read(R/'REPLAY_SUMMARY1087.json');summary['items']=[r for r in summary['items'] if r['item']!=name]+[{k:result[k] for k in ['item','step','verdict','forward_characters']}];write(R/'REPLAY_SUMMARY1087.json',summary)
    clock('stage1_replays_complete',item=name,verdict=verdict,reused_calls=reused)
    checkpoint('finish frozen replay with explicit incomplete historical reference sets')
if __name__=='__main__':main()
