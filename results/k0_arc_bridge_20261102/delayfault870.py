"""Extra semantic control: wrong delay actually encodes and gets its own null."""
from controls870 import load
from study870 import *
from report870 import render_tables
checkpoint('delay_semantic_control_before');rs,pp,ss=load('rehearsal');plans=read(D/'PLANS.json');counts=dict(Counter(r['id'] for r in rs));a='K0Q_D3_FIXED_F1L';i=next(i for i,p in enumerate(pp) if p['id']==a);old=pp[i]
s=next(s for s in ss if s['trial']==old['trial'] and s['plan_hash']==plans['F1L']);k=copy.deepcopy(old['key']);k['d']=2
wrong=packet870(s,k,a,'rehearsal');assert wrong['S']!=old['S'],'wrong delay did not change packet'
pp[i]=wrong;rs[i]=measure870(wrong);j=next(j for j,p in enumerate(pp) if p['trial']==wrong['trial'] and p['id']==a+'_NULL');pn=null870(wrong);pp[j]=pn;rs[j]=measure870(pn)
out=finalizer(rs,counts,'rehearsal',plans,pp);assert out['label']=='FAILED_CONTROL' and out['reason']=='delay off by one',out
assert json.loads(render(out))['label']=='FAILED_CONTROL'
report=render_tables(dict(result=out,groups={}));assert 'Verdict: FAILED_CONTROL' in report
z=read(D/'CONTROLS.json');z['semantic_delay_supplement']=dict(passed=True,label=out['label'],reason=out['reason'],actual_reencode=True,own_null=True,wrong_packet_hash=wrong['packet_hash'],cipher_changed=True,rendered_report=report);write(D/'CONTROLS.json',z)
freeze=read(D/'MAIN_RULE_FREEZE.json');freeze.update(utc=utc(),controls_sha256=filehash(D/'CONTROLS.json'),code={p.name:filehash(p) for p in D.iterdir() if p.suffix in ['.py','.cjs','.cpp']});write(D/'MAIN_RULE_FREEZE.json',freeze)
checkpoint('delay_semantic_control_complete')
