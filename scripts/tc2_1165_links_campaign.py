"""Pre-Eye-declared compact-link fallback; exposed synthetic packets only."""
from tc2_1165_campaign import *
from tc2_1165_links_runner import child as link_child
from tc2_1165_dispatch import normalize

def freeze():
    write(R/'LINKS_DECLARATION1165.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_Eye_import=True,model='SameTC2model, keys and packets; only clause representation differs.',derivation='Each binary selector has exactly one domain equality true. A read word is linked directly to each selected input under that equality. Each site has one next-state word: unchanged if no endpoint touches it; otherwise linked to the latest swap touching it. Inactive equal endpoints read identical values, so overlapping inactive guards agree. Retain every site/clock link; no full-bitblast tactic.',motivation='OriginalCNFAreachesSAT8/16but spendsminuteson underconstrained prefixes and over1GiB. Compact guarded links remove nested mux intermediates and share endpoint/source selectors. This choice uses synthetic data only.',controls='Same6complete exhaustive radius2keysets,2provedfaultsandno-doublemutant; mustPASSbefore full-sizecalls. Then a full-size known-key/naming/plaintext witness control at120seconds, with one600secondretry on a cap if stage time allows.',rungs=['OPEN_L24','A'],batch=256,plants=[0,1],cap_seconds=600,workers=2,memory_GiB=6,selection='First complete SAT key, physically verified. These reused exposed cases have zero fresh recovery/gate credit.',implementation=[pin(ROOT/'scripts'/p) for p in ('tc2_1165_links.py','tc2_1165_links_worker.py','tc2_1165_links_runner.py','tc2_1165_links_checks.py','tc2_1165_links_campaign.py')],schedule='After regular frozen ladder; pre-Eye pairs must finish before130minutes awake; post-Eye predeclared synthetic fallback pairs must finish before200minutes awake. Stop a pair unless600seconds plus closeout reserve remain. No new actual Eye fit with this variant absent a separate fresh owner gate.'))


def known_control():
    assert read(R/'CONTROLS_LINKS_1165.json')['status']=='PASS';rows=[]
    for cap in (120,600):
        if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+cap+20>=7800:
            rows.append(dict(status='UNRUN_STAGE2_TIME_LIMIT',cap=cap));break
        tag=f'LINKS_K_control_{cap}';packet=rung_packet('pilot0','K',cap);packet['batch']=256;got,rec=link_child('LINKS',packet,tag,cap);got,rec=normalize(tag,got,rec)
        if got.get('keys'):
            k=got['keys'][0];truth=read(G/'answers/pilot0.json');assert k['plaintext']==truth['source']['plaintext'] and k['T']==truth['key']['T'] and k['q']==truth['key']['q']
        rows.append(dict(status=got['status'],seconds=rec['seconds'],correct=1027 if got.get('keys') else None,receipt=rec))
        assert got['status'] not in ('UNSAT','ERROR'),('FAILED_LINKS_FULLSIZE_CONTROL',got)
        if got['status']!='CAPPED':break
    write(R/'LINKS_K_CONTROL1165.json',dict(rows=rows,status=rows[-1]['status']))

def call(rung,i):
    assert read(R/'CONTROLS_LINKS_1165.json')['status']=='PASS';tag=f'LINKS_b256_{rung}_pilot{i}';packet=rung_packet('pilot'+str(i),rung,600);packet['batch']=256
    got,rec=link_child('LINKS',packet,tag,600);got,rec=normalize(tag,got,rec)
    row=dict(tag=tag,rung=rung,plant=i,engine='LINKS',status=got['status'],reason=got['reason'],seconds=rec['seconds'],peak_rss_bytes=max(rec['peak_rss_bytes'],rec['wait4_ru_maxrss_bytes']),input=rec['input'],output=rec['output'],progress=got.get('progress',{}),receipt=rec,kind='pilot'+str(i),witnesses=len(got.get('keys',[])),reused_exposed_diagnostic=True)
    write(R/f'LINKS_CALL_{tag}.json',row)

def run():
    d=read(R/'LINKS_DECLARATION1165.json');assert read(R/'CONTROLS_LINKS_1165.json')['status']=='PASS'
    for p in d['implementation']:assert pin(ROOT/p['path'])==p
    rows=[]
    for rung in d['rungs']:
        phase_deadline=7800 if not (R/'EYE_IMPORT1165.json').exists() else 12000
        if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+620>phase_deadline:rows.append(dict(rung=rung,status='UNRUN_STAGE2_TIME_LIMIT' if phase_deadline==7800 else 'UNRUN_CLOSEOUT_RESERVE'));continue
        procs=[]
        for i in range(2):
            tag=f'LINKS_b256_{rung}_pilot{i}'
            if (R/f'LINKS_CALL_{tag}.json').exists():continue
            stream=(G/f'tmp/links_controller_{tag}.log').open('w');p=subprocess.Popen([sys.executable,__file__,'single',rung,str(i)],stdout=stream,stderr=subprocess.STDOUT);procs.append((p,stream,tag))
        for p,stream,tag in procs:
            rc=p.wait();stream.close();assert rc==0,('LINKS_CALL_WRAPPER',tag,(G/f'tmp/links_controller_{tag}.log').read_text()[-1500:])
        calls=[read(R/f'LINKS_CALL_LINKS_b256_{rung}_pilot{i}.json') for i in range(2)];write(R/f'LINKS_{rung}_PAIR_SEAL1165.json',dict(calls=calls,both_sealed_before_grading=True));grades=[grade(c) for c in calls];rows.append(dict(rung=rung,calls=calls,grades=grades));write(R/'LINKS1165.json',dict(status='IN_PROGRESS',rows=rows));clock('conditional_link_fallback_checkpoint',rung=rung,status=[c['status'] for c in calls])
    write(R/'LINKS1165.json',dict(status='COMPLETE',rows=rows,recovery_credit=0))
if __name__=='__main__':
    if sys.argv[1]=='single':call(sys.argv[2],int(sys.argv[3]))
    else:globals()[sys.argv[1]]()
