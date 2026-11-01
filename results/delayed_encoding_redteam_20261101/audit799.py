print('799_AUDIT_ENTRY',flush=True);import faulthandler;faulthandler.enable()
from runtime799 import *
from spec799 import *
from observer799 import patterns,canonical,legal
from cnf799 import project
from historical799 import project as historical
from validate799 import witness,validate_row
from pipeline799 import roundtrip,render
clock('stage4_before_complete_audit')
assert read('PILOT_GATE.json')['passed']
for row in read('INDEPENDENT_SEAL.json')['files']:assert sha(D/row['path'])==row['sha256']
tag=sys.argv[1] if len(sys.argv)>1 else 'audit'
root=D/'generated'/tag;assert not root.exists();root.mkdir()
rows=[];timings=[]
for p in cells():
 cell=name(p);before=time.monotonic();clock(tag+'_before_'+cell)
 path=root/(cell+'.tsv')
 out,err=run([str(D/'generated/catalogue799'),str(p['n']),str(p['a']),str(p['k']),str(p['d']),p['law'],'0' if tag=='audit' else '1',str(path),'0'],1800)
 meta=json.loads(out);expected=counts(p)
 assert meta['base_keys']==expected['base_keys'] and meta['pairs']==expected['pairs'] and meta['banks']==expected['banks'],('PHYSICAL_COUNTS',cell,meta,expected)
 physical_seconds=time.monotonic()-before;cat={};mult={};witnesses=0
 for line in path.read_text().splitlines():
  pair,m,w=line.split('\t');ct,pt=pair.split('/');c=tuple(map(int,ct));v=tuple(map(int,pt));text=(v[:5],v[5:]);m=int(m)
  assert pair not in mult;mult[pair]=m;cat.setdefault(c,set()).add(text)
  deck=witness(p,c,text,w)
  parts=w.split(':');B=tuple(map(int,parts[0]));R=tuple(map(int,parts[1]));Us=[tuple(map(int,x)) for x in parts[2:-1]]
  assert legal(p,B,R,Us,deck),('ILLEGAL_WITNESS',cell,pair,w)
  witnesses+=1
 assert witnesses==meta['projected_pairs'] and sum(mult.values())==expected['pairs']
 stats=dict(cell=cell,status=expected['status'],base_keys=meta['base_keys'],labelled_keys=expected['labelled_keys'],source_texts=expected['source_texts'],key_text_pairs=meta['pairs'],labelled_key_text_pairs=meta['pairs']*math.factorial(p['n']),patterns=0,labelled_fibres=0,nonempty=0,empty=0,named_classes=0,anonymous_classes=0,canonical_named_witness_multiplicity=0,all_labelled_witness_multiplicity=0,historical_compared=0,historical_not_supported=0,historical_raw_projections=0,rival_fibres=0,open_nonempty=0,representatives_reencrypted=witnesses,mismatches=0)
 newseconds=histseconds=0
 with (root/(cell+'.classes.jsonl')).open('w') as f:
  for c in patterns(7,p['n']):
   t=time.monotonic();new=project(p,(c[:5],c[5:]));newseconds+=time.monotonic()-t;truth=cat.get(c,set())
   if new!=truth:
    save('MISMATCH.json',dict(kind='OWN_EMITTER',cell=cell,cipher=c,physical=sorted(truth),new=sorted(new),affected_numerics_stopped=True));raise AssertionError('OWN_EMITTER_MISMATCH_STOP')
   hist=None
   if p['k']==2:
    t=time.monotonic();hist,raw=historical(p,(c[:5],c[5:]));histseconds+=time.monotonic()-t;stats['historical_raw_projections']+=raw;stats['historical_compared']+=1
    if hist!=truth:
     # A second independently expressed physical direction confirms before attribution.
     second=root/(cell+'.push_confirm.tsv');run([str(D/'generated/catalogue799'),str(p['n']),str(p['a']),str(p['k']),str(p['d']),p['law'],'1',str(second),'0'],1800)
     assert second.read_bytes()==path.read_bytes()
     save('MISMATCH.json',dict(kind='HISTORICAL_MECHANICAL_SOURCE_FALSE',cell=cell,cipher=c,physical=sorted(truth),new=sorted(new),historical=sorted(hist),independently_confirmed=True,affected_numerics_stopped=True,no_automatic_795_regrade=True));raise AssertionError('HISTORICAL_MISMATCH_STOP')
   else:stats['historical_not_supported']+=1
   r=max(c)+1;orbit=math.factorial(p['n'])//math.factorial(p['n']-r);stabilizer=math.factorial(p['n']-r)
   anon={canonical(sum(t,())) for t in truth};weighted={''.join(map(str,sum(t,()))):mult[''.join(map(str,c))+'/'+''.join(map(str,sum(t,())))]*stabilizer for t in sorted(truth)}
   stats['patterns']+=1;stats['labelled_fibres']+=orbit;stats['named_classes']+=len(truth);stats['anonymous_classes']+=len(anon);stats['nonempty']+=bool(truth);stats['empty']+=not truth;stats['rival_fibres']+=len(anon)>1;stats['open_nonempty']+=bool(truth) and r>p['f']
   stats['canonical_named_witness_multiplicity']+=sum(weighted.values());stats['all_labelled_witness_multiplicity']+=sum(weighted.values())*orbit
   f.write(json.dumps(dict(cipher=c,named=sorted(weighted),anonymous=sorted(anon),multiplicities=weighted,labelled_fibre_orbit=orbit,deck_stabilizer=stabilizer,new_equal=True,historical_equal=hist==truth if hist is not None else None),sort_keys=True,separators=(',',':'))+'\n')
 assert stats['labelled_fibres']==p['n']**7 and stats['all_labelled_witness_multiplicity']==stats['labelled_key_text_pairs']
 assert stats['patterns']==len(list(patterns(7,p['n'])))
 rows.append(stats);timings.append(dict(cell=cell,physical=physical_seconds,new=newseconds,historical=histseconds,total=time.monotonic()-before))
 save('generated/'+tag+'/SUMMARY.json',rows);save('generated/'+tag+'/TIMING.json',timings)
 print('799_CELL',cell,stats['nonempty'],stats['named_classes'],round(time.monotonic()-before,3),flush=True)
 clock(tag+'_checkpoint_'+cell)
# Whole frozen domain label is INPUT_LIMITED: original source=True needs nine bodies,
# and k1 has no unchanged795 implementation. Successful subdomain comparisons do not cure that.
report=dict(controls=True,order=True,inputs=False,complete=True,sensitive=True,timely=True,historical_mismatch=False,confirmed=False,own_mismatch=False,fibres=sum(x['patterns'] for x in rows),classes=sum(x['named_classes'] for x in rows),empty=sum(x['empty'] for x in rows))
result=roundtrip(report);assert validate_row(report,result)
save('generated/'+tag+'/FINAL_INPUT.json',report);save('generated/'+tag+'/FINAL_LABEL.json',result);(root/'ROW.md').write_text(render(report))
clock('stage4_'+tag+'_checkpoint')
