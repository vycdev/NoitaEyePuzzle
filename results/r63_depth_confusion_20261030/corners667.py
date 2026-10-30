import pathlib,json,collections
D=pathlib.Path(__file__).resolve().parent
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main/rows.jsonl');tallies=collections.Counter();floors={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
for line in P.open():
 r=json.loads(line); assert r['S2']==sum(r['lag_counts'][:32]); assert r['joint']==all(r['hits'].values())
 for f,v in floors.items():assert r['hits'][f]==(r[f]>=v and not(f=='closures' and r['closure_status']=='UNKNOWN') and not(f=='triangle_agreements' and r['triangle_failures']))
 o1=sum(r['opportunities'][:4]);o2=sum(r['opportunities'][4:8]);assert r['occupancy_1_4']==sum(r['lag_counts'][:4])/o1 and r['occupancy_5_8']==sum(r['lag_counts'][4:8])/o2
 corner=r['joint'] and 45<=r['S2']<=95 and r['occupancy_1_4']<=6/144 and r['occupancy_5_8']>=8/144;assert r['group_corner']==corner;tallies[r['id'],r['language'],bool(corner)]+=1
(D/'CORNER_IDENTITIES.json').write_text(json.dumps({'status':'PASS','definition':'joint five saved floors, S2 45..95, occupancy1..4 <= 6/144 and occupancy5..8 >= 8/144','counts':{str(k):v for k,v in sorted(tallies.items())},'limits':'floor input values independently recounted only on H_AUDIT sample'},indent=2)+'\n')
print('PASS',sum(tallies.values()))
