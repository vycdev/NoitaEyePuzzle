print('STAGE3_ENTRY761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from tables761 import *
t0=time.monotonic();clock('stage3_before');rows=list(stream(G/'fresh/rows.jsonl'));frame=[];counts=collections.Counter()
for p in stream(LANE/'results/return_tie_statistic_20261031/generated/fresh/packets.jsonl'):
 if p['w']!='R0'or p['machine']!='FRAME_PRODUCT_c32':continue
 p['arm']=p['machine'];strict_check(p['pt']);verify(p);r=packet_row(p,True);r['delimiter_X']=0
 delimiter=p['key']['letter_map'].index(0)
 for e in events(p['S']):
  if e['cross']and e['lag']<=32 and p['pt'][e['i']][e['c']]==delimiter and p['pt'][e['j']][e['c']]==delimiter:r['delimiter_X']+=1
 r['other_tie_X']=r['tie_X']-r['delimiter_X'];assert r['other_tie_X']>=0
 if counts[p['language']]<8:assert basic(p['S'])==slow(p['S']);counts[p['language']]+=1
 frame.append(r)
with(G/'frame_rows.jsonl').open('w')as f:
 for r in frame:f.write(json.dumps(r,separators=(',',':'))+'\n')
summary,instrument,models,power=stage3_tables(rows,frame);save('FRESH_TABLES.json',summary);save('TRANSFER_ARITHMETIC.json',transfer_arithmetic(rows+frame));save('INSTRUMENT.json',instrument);save('MODELS.json',models);save('POWER.json',power)
# Freeze score orientation, all boundaries and power before Eye placement. Eye constants were exposed.
save('STAGE3_SCORE_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),models_sha256=sha(P/'MODELS.json'),power_sha256=sha(P/'POWER.json'),code_sha256={n:sha(P/n)for n in('common761.py','tables761.py','stage3_761.py')},thresholds=dict(instrument_p=.01,branch_E_multiplier=1.5,power_bits=1,LR=4),fit_and_density_sources_disjoint=True))
eye=load(P/'EYE_RECOUNT.json');place=eye_placement(rows,models,eye);save('EYE_PLACEMENT.json',place);seal_ledger(dict(complete=True,instrument_pass=instrument['pass'],power_pass=power['pass_']))
z=finalizer(rows,place);save('VERDICT.json',z);(P/'VERDICT.txt').write_text(render(z));checkpoint('stage3',t0,status='PASS',label=z['label'],indicator=place['indicator'],FRAME_slow_balanced=dict(counts))
