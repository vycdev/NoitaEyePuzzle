"""Independent native-file recount and physical replay, after complete sealing."""
from an1063_common import *
definitions(ROOT/'scripts/tp1057_count_calls.py',{'parse'},globals())
def main():
    clock('independent_recount_before')
    seal=read(R/'PILOT_OUTPUT_SEAL1063.json');assert seal['complete'] and len(seal['streams'])==24
    phy={};definitions(ROOT/'scripts/hy1019_physical.py',{'physical_key','encrypt','decode'},phy)
    paths=list(sorted((OLD/'generated/inputs').glob('*.in')))+list(sorted((G/'inputs').glob('pilot_*.in')))
    rows=[];chars=0;witnesses=0
    for ip in paths:
        p=parse(ip);folder=OLD if ip.is_relative_to(OLD) else R;op=folder/'generated/outputs'/(ip.stem+'.jsonl')
        out=[json.loads(line) for line in op.read_text().splitlines()];ws=[z for z in out if z['type']=='witness'];summary=out[-1] if out else None
        if ip.stem=='control_fault1':assert not out
        else:assert summary and summary['type']=='summary'
        for h in ws:
            pt=decode_legal(h['keyword'],h['q'],p['ct'],p['cr'],p['a'],p['n'])
            assert pt is not None and encrypt(h['keyword'],h['q'],pt,p['a'],p['n'])==p['ct']
            flat=sum(pt,[]);assert all(flat[a]==flat[b] for a,b in p['opens'])
            assert p['mode']!=1 or all(flat[a]==flat[b] for a,b in p['pairs'])
            if p['n']==83:
                assert phy['decode']('M61_A4',h['keyword'],h['q'],p['ct'],p['a'])==pt
                assert phy['encrypt']('M61_A4',h['keyword'],h['q'],pt,p['a'])==p['ct']
            chars+=sum(map(len,pt));witnesses+=1
        rows.append(dict(name=ip.stem,origin='1057' if folder==OLD else '1063',kind='pilot' if ip.stem.startswith('pilot_') else 'control',input=pin(ip),output=pin(op),witnesses=len(ws),reencrypted_characters=len(ws)*sum(map(len,p['ct'])),cap=p['cap'],native_seconds=summary['seconds'] if summary else 0,status=summary['status'] if summary else 'EXPECTED_INPUT_REJECTION'))
    pilot=[z for z in rows if z['kind']=='pilot'];assert len(pilot)==sum(len(s['stages']) for s in seal['streams'])
    assert len({s['case']+'_'+s['arm'] for s in seal['streams']})==24
    assert sum(z['origin']=='1063' for z in rows)==sum(len(s['stages']) for s in seal['streams'][20:])
    # Only now reveal each planted packet once for an independent known-key replay.
    plants=[]
    for c in read(OLD/'PILOT_INPUT_SEAL1057.json')['cases']:
        if c['kind']!='plant':continue
        p=read(c['packet']['path']);a=read(c['answer']['path'])
        assert phy['encrypt']('M61_A4',a['w'],a['q'],a['text'],27)==p['ct']
        assert phy['decode']('M61_A4',a['w'],a['q'],p['ct'],27)==a['text']
        plants.append(dict(case=c['name'],characters=sum(map(len,a['text']))))
    historical=read(OLD/'GENERATED_MANIFEST1057.json');changed=[]
    for p in historical['files']:
        if sha(p['path'])!=p['sha256']:changed.append(p['path'])
    assert not changed,changed
    write(R/'INDEPENDENT_RECOUNT1063.json',dict(status='PASS',rows=rows,total_native_calls=len(rows),pilot_native_calls=len(pilot),control_native_calls=len(rows)-len(pilot),pilot_portfolios=24,new_native_calls=sum(z['origin']=='1063' for z in rows),new_portfolios=4,witnesses=witnesses,witness_reencrypted_characters=chars,pilot_witness_reencrypted_characters=sum(z['reencrypted_characters'] for z in pilot),plant_answer_replay_characters=sum(z['characters'] for z in plants),plant_answer_replays=plants,native_seconds=sum(z['native_seconds'] for z in rows),historical_generated_files_unchanged=len(historical['files']),counting='Each native witness counted once, each planted answer replay once. Historical development replay3081characters remains a separate prior category, not new work.'))
    clock('independent_recount_checkpoint',native_calls=len(rows),witnesses=witnesses,witness_characters=chars)
if __name__=='__main__':main()
