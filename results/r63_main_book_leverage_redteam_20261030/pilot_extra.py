import census as c,validate as v,json,time,datetime
c.stamp('supplemental_pilot_before');p=json.load(open(c.D/'PILOT.json'));ids=set(p['pilot_blocks']);selected=[]
t=time.monotonic()
for line in open(c.ROOT/'generated/main/packets.jsonl'):
 q=json.loads(line)
 if q['trial'] in ids and q['id'] in c.ARMS:selected.append(q)
read=time.monotonic()-t;assert len(selected)==36
t=time.monotonic()
for q in selected:
 g=c.graph(q['S'],q['H']); gg=v.graph2(q['S'],q['H']);assert g==gg
second=(time.monotonic()-t)/2 # Two graph calculations, charge full time to second recount conservatively.
second*=2
# Time independent exact-rational table audit and the producer-row comparison input pass.
rows=[]
for i in range(4096):
 book=1400 if i<1024 else 1342 if i<2048 else 11940 if i<3072 else 13691;lang='en' if i<2048 else 'fi'
 for j,a in enumerate(c.ARMS):rows.append(dict(trial=i,language=lang,book=book,id=a,C5=(i+j)%3==0,J5=(i+j)%2==0,S2=60))
t=time.monotonic();tab=c.writer(rows,c.G/'supplemental_pilot');v.rational_audit(rows,tab);audit=time.monotonic()-t
t=time.monotonic();n=sum(1 for line in open(c.ROOT/'generated/main/rows.jsonl') if json.loads(line)['id'] in c.ARMS);rowread=time.monotonic()-t;assert n==12288
# Three complete input passes priced by measured original authentication plus the measured targeted scan.
auth=json.load(open(c.D/'AUTH.json'))['seconds'];forecast=p['forecast_seconds_with_1200_reserve']+2*(second*4096/12+audit+rowread+3*auth+read)
elapsed=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat('2026-10-30T11:01:17+00:00')).total_seconds();status='PASS' if forecast<=5400 and forecast<=7200-elapsed else 'UNPOWERED_RUNTIME'
c.put(c.D/'PILOT_EXTRA.json',{'status':status,'second_graph_plus_primary_36_seconds':second,'independent_rational_audit_and_writer_4096_seconds':audit,'producer_row_scan_seconds':rowread,'targeted_packet_scan_seconds':read,'full_authentication_load_seconds':auth,'forecast_seconds_including_1200_reserve':forecast,'elapsed':elapsed,'method':'initial forecast plus twice the measured graph pair scaled to 4096 blocks, independent consumer, score scan, three full authentication/load passes and one target scan'})
c.stamp('supplemental_pilot_checkpoint');print(status,forecast,flush=True);assert status=='PASS'
