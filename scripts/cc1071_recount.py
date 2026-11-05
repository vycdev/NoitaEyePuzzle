"""Independent position/window arithmetic and inverse-site physical replay."""
from cc1071_common import *
def inverse_replay(key,text):
    if key['kind']=='A4':
        scope=dict(globals());definitions(ROOT/'scripts/rt1052_physical.py',{'keyspace','decode_legal'},scope)
        return scope['decode_legal'](key['w'],key['q'],text,[[] for _ in text],27)
    inverses=[]
    for action in key['actions']:
        assert sorted(action)==list(range(83));inv=[0]*83
        for site,oldsite in enumerate(action):inv[oldsite]=site
        inverses.append(inv)
    cipher=[]
    for body in text:
        sites=[0]*83
        for site,face in enumerate(key['reset']):sites[face]=site
        output=[]
        for letter in body:
            output.append(sites.index(key['bank'][letter]));sites=[inverses[letter][p] for p in sites]
        cipher.append(output)
    return cipher
def arithmetic(cores,text):
    actual={};falsewindows=0
    for h in cores:
        bad=False
        for a,b in zip(range(h['s'],h['t']),range(h['u'],h['v'])):
            unequal=text[h['i']][a]!=text[h['j']][b];actual[h['i'],h['j'],a,b]=unequal;bad |= unequal
        falsewindows+=bad
    planted=set()
    for i in range(9):
        for j in range(i+1,9):
            if i<3 and j<3:s,t=54+3*i,54+3*j
            elif i>=3:s,t=50+2*(i-3),50+2*(j-3)
            else:continue
            for delta in range(34):planted.add((i,j,s+delta,t+delta))
    return dict(certified_positions=len(actual),false_positions=sum(actual.values()),false_windows=int(falsewindows),windows=len(cores),true_copy_positions=len(planted),kept_true_copy_positions=len(planted&actual.keys()))
def main():
    clock('stage4_skipped_and_stage5_before',stage4_calls=0,reason='CORES_WEAK')
    pins=read(R/'PINS1071.json');assert all(sha(p['path'])==p['sha256'] for p in pins['files'])
    freeze=read(R/'CERTRULE1071.json');assert sha(freeze['rule_source']['path'])==freeze['rule_source']['sha256']
    cases=read(R/'VALIDATION_PLANTS1071.json')['cases'];sealed=read(R/'OUTPUT_SEAL1071.json');grades=read(R/'FRESH_RESULT1071.json');rows=[];chars=0;detected=0
    assert sealed['rule_sha256']==sha(R/'CERTRULE1071.json')
    for c,o,g in zip(cases,sealed['cases'],grades['rows']):
        assert c['id']==o['id']==g['id']
        for p in [c['input'],c['answer'],o['output']]:assert sha(p['path'])==p['sha256']
        ct=read(c['input']['path'])['ciphertext'];answer=read(c['answer']['path']);out=read(o['output']['path']);text=answer['plaintext'];key=answer['key'];assert list(map(len,ct))==L
        if key['kind']=='A4':assert inverse_replay(key,ct)==text
        else:assert inverse_replay(key,text)==ct
        chars+=sum(map(len,text));assert all(a!=b for b in ct for a,b in zip(b,b[1:]))
        for h in out['detected']:
            x=ct[h['i']][h['s']:h['t']];y=ct[h['j']][h['u']:h['v']]
            assert len(x)==h['n'] and all((x[a]==x[b])==(y[a]==y[b]) for a in range(len(x)) for b in range(a))
        for h in out['cores']:
            orig=out['detected'][h['original_id']];m=freeze['selected']['rule']['margin']
            assert [h['s'],h['t'],h['u'],h['v']]==[orig['s']+m,orig['t']-m,orig['u']+m,orig['v']-m]
            assert h['n']>=freeze['selected']['rule']['min_length']
        a=arithmetic(out['cores'],text);assert all(a[k]==g[k] for k in a)
        if c['kind']=='plant':
            # Check every imposed cell directly, including transitive pairs.
            for i in range(9):
                for j in range(i+1,9):
                    if i<3 and j<3:s,t=54+3*i,54+3*j
                    elif i>=3:s,t=50+2*(i-3),50+2*(j-3)
                    else:continue
                    assert text[i][s:s+34]==text[j][t:t+34]
        detected+=len(out['detected']);rows.append(dict(id=c['id'],kind=c['kind'],detected=len(out['detected']),**a))
    plant=[r for r in rows if r['kind']=='plant'];total={k:sum(r[k] for r in plant) for k in ['certified_positions','false_positions','false_windows','windows','true_copy_positions','kept_true_copy_positions']}
    assert all(total[k]==grades['pooled'][k] for k in total)
    assert sum(r['false_windows']==0 for r in plant)==grades['pooled']['plants_with_no_false_window']
    assert sum(r['windows'] for r in rows if r['kind']=='null')==grades['null_windows']
    eyes=read(R/'CORES1071.json');assert len(eyes['passages'])==18 and sum(p['core'] is not None for p in eyes['passages'])==eyes['surviving']
    assert eyes['rule_applications']==1 and eyes['packet']['source_content_reads']==1 and eyes['packet']['sha256']==PACKET_SHA
    assert read(R/'JOINT_PRICE1071.json')['stage4_calls']==0
    method_counts=dict(inverse_site_packets=sum(c['family']!='A4' for c in cases),independent_A4_inverse_packets=sum(c['family']=='A4' for c in cases))
    write(R/'RECOUNT1071.json',dict(status='PASS',fresh_cases=len(cases),plants=12,nulls=4,physical_characters=chars,raw_detected_windows=detected,certified_windows=sum(r['windows'] for r in rows),certified_plant_windows=total['windows'],false_whole_windows=total['false_windows'],unique_aligned_positions=total['certified_positions'],false_positions=total['false_positions'],retained_imposed_positions=total['kept_true_copy_positions'],imposed_positions=total['true_copy_positions'],rule_applications=dict(development_candidates=freeze['menu_size'],development_packets_per_candidate=8,fresh=16,eye=1),detector_calls=dict(development_primary=16,development_independent=16,fresh_primary=16,fresh_independent=16,eye_primary=1,eye_independent=1),development_note='Two preplant development passes over the same8exposed packets; initial selector preserved, final selector frozen before fresh data.',eye_survivors=eyes['surviving'],eye_packet_not_reopened=True,solver_calls=0,recovery_gate_calls=0,rows=rows,pinned_files_preserved=len(pins['files'])))
    record=read(R/'RECOUNT1071.json');record['physical_method_counts']=method_counts;write(R/'RECOUNT1071.json',record)
    clock('stage5_recount_complete',cases=len(cases),characters=chars,detected_windows=detected)
if __name__=='__main__':main()
