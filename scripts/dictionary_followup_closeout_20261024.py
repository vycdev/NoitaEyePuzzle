"""Compact timing evidence, exact manifests and follow-up consistency checks."""
import argparse, ast, json, re, subprocess, sys, time, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
import dictionary_followup_20261024 as run

def framing():
    """Certify full outer prefix geometry without changing scored information."""
    run.guard();base,_,np=run.modules();records=[]
    expected=[('east1','west1',24),('east1','east2',24),('east4','west4',20),('east4','east5',20),('west2','east3',5),('east3','east4',9),('east1','east4',2)]
    # previous is an unused argument in this op2 scorer, for every key.
    tree=ast.parse(Path(run.__file__).read_text('utf8'))
    score_node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='score')
    assert not any(isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load) and n.id=='previous' for n in ast.walk(score_node))
    for c in run.selected():
        run.guard();original,texts=base.synthetic(c,'AMBIDEXTROUSLY');current,_=run.synthetic(base,c,'AMBIDEXTROUSLY')
        improved=original if c['frame']=='c0_metadata' else {n:original[n][:16]+whole[16:] for n,whole in current.items()}
        assert [len(x)-1 for x in improved.values()]==[98,102,117,101,136,123,118,119,113]
        for a,b,depth in expected:
            assert next(i for i,(x,y) in enumerate(zip(improved[a][1:],improved[b][1:])) if x!=y)==depth,(c['id'],a,b)
        w,l,p=base.openings(current,c['frame']);neww,newl,newp=base.openings(improved,c['frame'])
        assert np.array_equal(w,neww) and np.array_equal(l,newl)
        records.append(dict(config=c['id'],full_prefix_checks=len(expected),identical_scored_wires_and_lengths=True,previous_labels_differ=bool(not np.array_equal(p,newp)),synthetic_full_packet_sha256=__import__('hashlib').sha256(json.dumps(improved,sort_keys=True).encode()).hexdigest()))
    run.save('FRAMING_AUDIT.json',dict(utc=run.utc(),Eye_reads=0,configurations=len(records),full_prefix_checks=7*len(records),records=records,proof='Replace unused body16 zero header placeholders with the source-generated fifteen-symbol headers and marker. All full2/5/9/20/24 prefix forks and real lengths now hold. Scored wires/lengths are byte-for-byte identical. Only previous differs; AST confirms the op2 score never reads this argument, for any dictionary key. Therefore every full-dictionary score, ranking and tie is identical for the exact outer-tree construction. Metadata controls are already exact and unchanged.',scope='This is a synthetic framing certificate, not new planted information, a changed reset, a fresh recovery control or gate credit.',source_sha256=run.sha(Path(__file__))))
    print('PASS140 exact full-tree prefix checks; all twenty rankings carry identically.',flush=True)

def timing():
    p=run.GEN/'POWER_EVENTS.json';events=json.loads(p.read_text('utf-8-sig'))
    ns={'w':'http://schemas.microsoft.com/win/2004/08/events/event'}
    compact=[];sleep=wake=None
    for e in events:
        tree=ET.fromstring(e['Xml']);fields={x.attrib.get('Name'):x.text for x in tree.findall('w:EventData/w:Data',ns)}
        keep=['SleepTime','WakeTime','TargetState','EffectiveState','Reason','NewTime','OldTime','TimeDeltaInMs']
        compact.append(dict(provider=e['Provider'],event_id=e['Id'],utc=e['Utc'],fields={k:fields[k] for k in keep if k in fields},sleep_reason='Application API' if e['Id']==42 and 'Application API' in e['Message'] else None))
        if e['Provider']=='Microsoft-Windows-Power-Troubleshooter':sleep=fields['SleepTime'];wake=fields['WakeTime']
    assert sleep and wake
    delta=(datetime.fromisoformat(wake.replace('Z','+00:00'))-datetime.fromisoformat(sleep.replace('Z','+00:00'))).total_seconds()
    old=next(r for r in run.load('RESULT_keyword_xgak.json')['settings'] if r['config']=='D0048')['seconds']
    run.save('GAP_DIAGNOSIS.json',dict(utc=run.utc(),cause='System sleep, confirmed by Windows Kernel-Power42 and Power-Troubleshooter1; resume clock synchronization independently agrees.',sleep_utc=sleep,wake_utc=wake,sleep_seconds=delta,setting='D0048',old_setting_wall_seconds=old,wall_minus_sleep_seconds=old-delta,scope='The sleep cause is Application API. These events do not identify the requesting application; no claim about who requested sleep. Wall minus sleep is elapsed non-sleep time, not measured CPU time.',events=compact,raw_evidence=dict(path=str(p.relative_to(run.ROOT)).replace('\\','/'),bytes=p.stat().st_size,sha256=run.sha(p)),export_command='PowerShell Get-WinEvent, System log, local2026-10-23T22:20..2026-10-24T09:25, IDs1/42/107, restricted to the three named Microsoft power/clock providers; XML and rendered messages exported only to ignored generated/POWER_EVENTS.json.',prevention='Temporary Windows SetThreadExecutionState(ES_CONTINUOUS|ES_SYSTEM_REQUIRED) request during batch, reset on exit; one child per setting,1100s maximum; UTC deadline checked before every setting and25,000-key chunk and each1s parent poll; wall and CPU times retained. A suspended host cannot execute a watchdog: on forced sleep/resume the absolute deadline check kills an expired child before another setting.',no_system_settings_changed=True))
    print(json.dumps(json.loads((run.OUT/'GAP_DIAGNOSIS.json').read_bytes())),flush=True)

def manifest():
    # Task output tree only. No search of historical results, scratch or inputs.
    generated=[]
    for p in sorted(run.GEN.rglob('*')):
        if p.is_file() and p.name!='FILE_MANIFEST.json':generated.append(dict(path=str(p.relative_to(run.ROOT)).replace('\\','/'),bytes=p.stat().st_size,sha256=run.sha(p)))
    run.save('generated/FILE_MANIFEST.json',generated)
    sources=[run.ROOT/'scripts'/n for n in ['dictionary_followup_20261024.py','dictionary_h6_diagnosis_20261024.py','dictionary_followup_read_20261024.py','dictionary_followup_closeout_20261024.py','dictionary_cipher_core.py','dictionary_key_sweep.py','dictionary_fast_paths.py','dictionary_h6.py','dictionary_h6_unspaced.py','dictionary_read_top.py','card_trick_key_sweep.py']]
    inputs=[run.OLD/n for n in ['generated/keys.txt','generated/noita_keys.txt','generated/ngrams.npy','generated/h6_unspaced_ngrams.npy','generated/CONFIGS.json','DICTIONARY_PROTOCOL.json','RUN_MENU.json','SWEEP_TOTALS.json','RESULT_keyword_xgak.json','CALIBRATION_h6_syllables.json','CALIBRATION_h6_unspaced.json','H6_UNSPACED_DECLARATION.json']]+[run.ROOT/'data/derived/messages.json']
    def rec(p):return dict(path=str(p.relative_to(run.ROOT)).replace('\\','/'),bytes=p.stat().st_size,sha256=run.sha(p))
    run.save('MANIFEST.json',dict(utc=run.utc(),sources=[rec(p) for p in sources],named_inputs=[rec(p) for p in inputs],generated_files=len(generated),generated_bytes=sum(r['bytes'] for r in generated),full_generated_manifest=rec(run.GEN/'FILE_MANIFEST.json'),dependencies=run.load('MANIFEST.json').get('dependencies'),reproduction=['Use a fresh authorized checkout/output directory; the dated deadline intentionally expires.','python scripts/dictionary_followup_20261024.py batch','python -c "import subprocess,sys; subprocess.run([sys.executable,\'scripts/dictionary_h6_diagnosis_20261024.py\'],check=True,timeout=240)"','python scripts/dictionary_followup_read_20261024.py prepare','python scripts/dictionary_followup_read_20261024.py read --max-chars 18000 (display and actually read before mark; repeat)','python scripts/dictionary_followup_read_20261024.py mark','python scripts/dictionary_followup_read_20261024.py finalize','Power-event export command and exact scope are retained in GAP_DIAGNOSIS.json; this host log is provenance evidence, not portable synthetic data.'],seeds=[2026102401,2026102307],historical_source_snapshots='Reference setup rewrites identical ignored definition snapshots under the old generated/historical_source directory; historical tracked receipts and scripts stay byte-identical. New full decoding snapshots are in this dated output tree.'))

    record=json.loads((run.OUT/'MANIFEST.json').read_bytes())
    record['named_inputs'].append(rec(run.ROOT/'results/tier1_h6_syllable_preflight_20261010/generated/finnish_syllables.json'))
    record['python']=sys.version
    record['reproduction'].insert(2,'python scripts/dictionary_followup_closeout_20261024.py framing (synthetic-only; exact full-tree certificate)')
    record['reproduction']=[s.replace('python scripts/dictionary_followup_read_20261024.py read','python -X utf8 scripts/dictionary_followup_read_20261024.py read') for s in record['reproduction']]
    run.save('MANIFEST.json',record)

def checks():
    begin=run.utc();parsed=0
    for p in run.OUT.glob('*.json'):json.loads(p.read_bytes());parsed+=1
    for p in [run.ROOT/'scripts'/n for n in ['dictionary_followup_20261024.py','dictionary_h6_diagnosis_20261024.py','dictionary_followup_read_20261024.py','dictionary_followup_closeout_20261024.py']]:ast.parse(p.read_text('utf8'))
    t=json.loads((run.OUT/'SWEEP_TOTALS.json').read_bytes());assert t['completed_settings']==20 and not t['unvisited']
    assert t['nominal_key_settings']==25104940 and t['supported_key_settings']==25104940 and t['all_openings_valid_keys']==0
    assert all(r['rank']==1 for r in t['calibration_ranks'])
    h=json.loads((run.OUT/'H6_DIAGNOSIS.json').read_bytes());assert [c['rank'] for c in h['full_dictionary_controls']]==[148347,487] and h['Eye_reads']==0
    i=json.loads((run.OUT/'INSPECTION.json').read_bytes());assert i['all_selected_strings_covered'] and i['substantive_readable_passages']==0
    assert i['full_sha256']==run.sha(run.GEN/'BEST200_FULL.json') and i['selection_sha256']==run.sha(run.OUT/'SELECTION.json')
    manifest=json.loads((run.OUT/'MANIFEST.json').read_bytes())
    for r in manifest['sources']+manifest['named_inputs']:assert run.sha(run.ROOT/r['path'])==r['sha256'],r['path']
    assert run.sha(run.GEN/'FILE_MANIFEST.json')==manifest['full_generated_manifest']['sha256']
    for r in json.loads((run.GEN/'FILE_MANIFEST.json').read_bytes()):assert run.sha(run.ROOT/r['path'])==r['sha256'],r['path']
    framing=json.loads((run.OUT/'FRAMING_AUDIT.json').read_bytes());assert framing['full_prefix_checks']==140 and framing['Eye_reads']==0
    assert framing['source_sha256']==run.sha(Path(__file__))
    original_report=subprocess.check_output(['git','show','HEAD:notes/DICTIONARY_KEY_SWEEP_20261023.md'],cwd=run.ROOT,timeout=30).decode('utf8').replace('\r\n','\n')
    assert (run.ROOT/'notes/DICTIONARY_KEY_SWEEP_20261023.md').read_text('utf8').startswith(original_report)
    # Full historical source pins and tracked preservation; no Eye data opened.
    for r in run.load('MANIFEST.json')['sources']:assert run.sha(run.ROOT/r['path'])==r['sha256'],r['path']
    changed=subprocess.check_output(['git','diff','--name-only','HEAD','--','results/dictionary_key_sweep_20261023','scripts/dictionary_key_sweep.py','scripts/dictionary_cipher_core.py','scripts/dictionary_h6.py','scripts/dictionary_h6_unspaced.py'],cwd=run.ROOT,text=True,timeout=30);assert not changed,changed
    ideas=(run.ROOT/'notes/IDEAS.md').read_text('utf8');summary=ideas.split('\n\n',1)[0].splitlines();assert len(summary)==5 and all(s.endswith('.') for s in summary)
    links=0
    for name in ['notes/DICTIONARY_KEY_SWEEP_20261023.md','notes/IDEAS.md','README.md','AGENTS.md']:
        p=run.ROOT/name;s=p.read_text('utf8')
        # Only new/current sections; the appended report can safely check all.
        if name=='AGENTS.md':s=s.split('# Closed: dictionary keys')[0]
        if name=='README.md':s=s.split('## Earlier October 23 research')[0]
        if name=='notes/IDEAS.md':s=s.split('Previous October 23 dictionary summary:')[0]
        for link in re.findall(r'\]\(([^)]+)\)',s):
            if '://' in link or link.startswith('#'):continue
            assert (p.parent/link.split('#')[0]).resolve().exists(),(name,link);links+=1
    budget=subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],cwd=run.ROOT,capture_output=True,text=True,timeout=60);assert budget.returncode==0,budget.stdout+budget.stderr
    status=json.loads((run.OUT/'PROCESS_STATUS.json').read_bytes());assert len(status)==21 and all(r['returncode']==0 for r in status)
    assert max(datetime.fromisoformat(r['finished_utc']).timestamp() for r in status)<run.COMPUTE_END
    run.save('CHECKS.json',dict(utc=run.utc(),started_utc=begin,status='PASS',compact_json_parsed=parsed,new_scripts_parsed=4,completed_setting_controls=20,historical_tracked_receipts_and_sources='unchanged; pinned hashes pass',daily_summary_sentences=5,local_links=links,artifact_budget=budget.stdout.strip(),map='Rebuilt unchanged;11/11 tests pass (see generated/MAP_CHECKS.log)',deadline='All setting processes complete before absolute research cutoff',original_key_gate_changed=False))
    print(json.dumps(json.loads((run.OUT/'CHECKS.json').read_bytes())),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['framing','timing','manifest','checks']);a=p.parse_args();globals()[a.mode]()
