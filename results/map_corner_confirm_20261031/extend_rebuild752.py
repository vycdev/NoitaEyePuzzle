from pathlib import Path
p=Path(__file__).with_name('rebuild_extra752.py');s=p.read_text()
s=s.replace('from site752 import midp','from site752 import midp,closure_stats,scope')
s=s.replace("scope=group+('/no33_64' if red else '/full');obs=z['observed'][scope]", "scopekey=group+('/no33_64' if red else '/full');ss=scope(load(O/'SITES.json')['surviving'],group);ss=[h for h in ss if not red or h[2]-fork(h[0],h[1])<=32];obs=closure_stats(ss,detail=True);new['observed'][scopekey]=obs")
s=s.replace("new['nulls'][scope+'/'+family]=v","new['nulls'][scopekey+'/'+family]=v")
s=s.replace("power=load(P/'SITE_POWER.json');p=float", """power=load(P/'SITE_POWER.json')
 import site752 as site_module
 from native752 import fast
 oldsave=site_module.save;oldclock=site_module.clock;oldprimary=site_module.primary
 site_module.save=lambda n,x,base=d:oldsave(n,x,base);site_module.clock=lambda *a,**k:None;site_module.primary=lambda sites,es:fast(sites,es)['MERGES']
 replay=site_module.power_check();assert objsha(replay)==objsha(power);site_module.save=oldsave;site_module.clock=oldclock;site_module.primary=oldprimary
 for near in z['near_explanations']:
  i,a,b=near['equality'];u=graph(ES+[Geo.siteedge(h['site']) for h in near['site_path']],True);assert u.root(OFF[i]+a)==u.root(OFF[i]+b)
  assert near['disappears_without33_64']==(near['equality'] not in new['observed']['all/no33_64']['near'])
 checks['near_site_paths']=True
 p=float""")
s=s.replace("save('EXTRA_REBUILD.json',dict(status='PASS'", """from main752 import power as power_replay
 pp=power_replay();save('POWER.json',pp,d);assert objsha(load(d/'POWER.json'))==objsha(load(P/'POWER.json'));checks['whole_rule_power2000']=True
 if (P/'POWER_ALLOCATION.json').exists():
  aa=load(P/'MAIN_ALLOCATION.json');pp=power_replay(aa['n'],aa['null_n'],aa['arms']);save('POWER_ALLOCATION.json',pp,d);assert objsha(load(d/'POWER_ALLOCATION.json'))==objsha(load(P/'POWER_ALLOCATION.json'));checks['allocation_power']=True
 save('EXTRA_REBUILD.json',dict(status='PASS'""")
p.write_text(s)
