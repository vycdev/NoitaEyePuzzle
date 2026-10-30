"""Replay serialized packets and summaries, then regenerate each carrier exactly."""
from common582 import *
import study582 as T
from second582 import verify
def main():
    clock('delivery_replay_before',True);checkseal('FREEZE.json');checkseal('MAIN_FREEZE.json')
    for q in json.loads((D/'INPUTS.json').read_text())['files']:assert pin(ROOT/q['path'])==q
    out={}
    for name,n in (('pilot',16),('main',64)):
        qs=T.rows(G/name/'packets.jsonl');by={(q['trial'],q['id']):q for q in qs};ss=[];chars=0
        for q in qs:
            if q['control']:T.S.null_verify(q,by[q['trial'],q['parent_id']])
            else:chars+=verify(q)
            ss.append(T.score(q))
        assert ss==T.rows(G/name/'scores.jsonl');z=T.aggregate(ss,n);assert z==json.loads((D/(name.upper()+'_SUMMARY.json')).read_text())
        assert T.table(z)==(D/(name.upper()+'_TABLE.md')).read_text()
        if name=='pilot':assert T.select(z)==json.loads((D/'PILOT_GATE.json').read_text())['selection']
        else:
            gate=json.loads((D/'PILOT_GATE.json').read_text());assert T.finish(ss,z,gate['selection']['kept'])==json.loads((D/'VERDICT.json').read_text())
        replay=G/name/'replayed_packets.jsonl'
        node('worker582.cjs',G/name/'jobs.json',replay,START.timestamp()+CAP-RESERVE,timeout=clock(name+'_regeneration_before',True))
        assert pin(replay)['sha256']==pin(G/name/'packets.jsonl')['sha256']
        # Shared tape prefixes and initial deck/read/S are paired by trial.
        originals=[q for q in qs if not q['control']];paired_checks=0
        for q in originals:
            if q['key']['kind']=='RAIL':continue
            core=by[q['trial'],'K0']['key'];k=q['key']
            for f in ('deck','read','S'):assert k[f]==core[f]
            for tape,full in zip(k['tapes'],core['tapes']):assert tape==full[:len(tape)]
            paired_checks+=1
        out[name]=dict(packet_rows=len(qs),roundtrip_characters=chars,byte_identical_regeneration=True,paired_tape_prefix_checks=paired_checks,summary_table_verdict_rebuilt=True)
        clock(name+'_replay_checkpoint',True)
    save('REPLAY.json',dict(status='PASS',stages=out,inputs=len(json.loads((D/'INPUTS.json').read_text())['files']),limits='Detectors, source law, scalar and graph counters remain inherited. Independent encoder and inverse arithmetic do not constitute external independent replication. All regenerated arrays are synthetic.'))
    clock('delivery_replay_checkpoint',True)
if __name__=='__main__':main()
