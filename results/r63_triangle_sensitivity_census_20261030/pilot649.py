import census649 as c,run649 as r
import collections,json,time,subprocess,os,pathlib,hashlib,datetime
c.clock('pilot_start');start=time.monotonic();qs=c.load();by={(q['trial'],q['id']):q for q in qs}
trials=[632300004,632300005];langs=collections.Counter(by[t,'K0']['language'] for t in trials)
for q in qs:
 if q['id']!='K0' or q['trial'] in trials:continue
 lang=q['language']
 if langs[lang]<2:trials.append(q['trial']);langs[lang]+=1
 if len(trials)==4:break
assert langs=={'en':2,'fi':2}
jobs=[{'id':arm,'stage':'confirmation','trial':t} for t in trials for arm in ('K0','LF4_TC6','QT_TC6_3','R_6_3')];(c.G/'pilot_jobs.json').write_text(json.dumps(jobs)+'\n')
env=os.environ.copy();env.update(EDIT_NAMESPACE='632000000',NOITA_DATA_ROOT=str(c.G/'public'))
out=c.G/'pilot_packets.jsonl';genstart=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(c.D/'regenerate649.cjs'),str(c.G/'pilot_jobs.json'),str(out)],env=env,check=True)
gensec=time.monotonic()-genstart; regen=[json.loads(s) for s in out.open()];assert all(q==by[q['trial'],q['id']] for q in regen if q['id'] in c.ARMS)
rows=[]; countstart=time.monotonic()
for t in trials:
 for arm in c.ARMS:
  q=by[t,arm];x=c.measure(q);assert r.literal(q)==(x['support'],x['conflicts'],x['paths']);rows.append(x)
  if not q['control']:assert all(c.physical(q['key'],a)==b and c.physical(q['key'],b,True)==a for a,b in zip(q['pt'],q['S']))
  else:
   p=by[t,'R_6_3'];assert all(collections.Counter(a)==collections.Counter(b) and all(a[i]!=a[i-1] for i in range(1,len(a))) for a,b in zip(q['S'],p['S']))
report,md=r.writer(rows);(c.G/'pilot_report.json').write_text(report);(c.G/'pilot_report.md').write_text(md);assert json.loads(report)==r.report(rows) and md==r.markdown(json.loads(report))
assert [c.decide(next(x for x in rows if x['trial']==632300005 and x['id']=='QT_TC6_3'),t)['C'] for t in c.TS]==[True,False,False]
sec=time.monotonic()-start;countsec=time.monotonic()-countstart;forecast=2*(countsec*128+gensec*4+120)+1200;remaining=10800-(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(os.environ.get('CENSUS_START','2026-10-30T10:14:29+00:00'))).total_seconds()
c.save('PILOT.json',{'trials':trials,'balanced':dict(langs),'carriers':len(rows),'elapsed_seconds':sec,'four_block_regeneration_seconds':gensec,'four_block_measure_and_report_seconds':countsec,'doubled_forecast_seconds_including_1200_reserve':forecast,'forecast_limit_seconds':5400,'pass':forecast<=5400 and forecast<=remaining,'scope':'includes regeneration, physical, graph enumeration and empty report; bootstrap runtime assessed separately','report':json.loads(report)})
c.clock('pilot_complete');print(json.dumps({'trials':trials,'seconds':sec,'forecast':forecast,'remaining':remaining,'pass':forecast<=5400 and forecast<=remaining}))
