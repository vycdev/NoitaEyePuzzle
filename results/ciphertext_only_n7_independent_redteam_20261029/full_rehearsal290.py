"""Exercise the actual eight-row evaluator and clean replay before the freeze."""
import copy,json,shutil
from fractions import Fraction as Q
from pipeline290 import *
clock('full_rehearsal_before');oracle=history();from source_probability import probability
plants=list(range(290090000,290090004));nulls=list(range(290091000,290091004));p,ct,answer=oracle.make_case(7,4,plants[0]);raw=answer['plaintext'];rawkey=answer['key'];flatraw=flat(raw);canon=canonical(flatraw)
order=list(dict.fromkeys(flatraw));assert len(order)==3
key={**rawkey,'read':[rawkey['read'][i] for i in order],'pairs':[rawkey['pairs'][i] for i in order],'actions':[rawkey['actions'][i] for i in order]};text=split(canon,p['lengths']);assert encode(key,text)==ct
s=rawkey['S'];readers=rawkey['read'];bank=set(readers);inv=[s.index(x) for x in range(7)];k=sum(inv[x] not in bank for x in readers);nf=ng=0
for j,r in enumerate(readers):
 if inv[r] in bank:continue
 x,y=rawkey['pairs'][j][0];nf+=(x in bank and y in bank);ng+=(x not in bank and y not in bank)
weight=coefficient(100*k+10*nf+ng);source=probability(p,text);assert source>0
for i in range(4):
 packet={'tag':plants[i],'params':p,'ciphertext':ct};null=null_for(packet,nulls[0]);null['tag']=nulls[i]
 save(f'generated/solver/{plants[i]}.input.json',packet);save(f'generated/evaluator/{plants[i]}.answer.json',answer);save(f'generated/solver/{nulls[i]}.input.json',null)
 line='\t'.join(['5',''.join(map(str,canon)),','.join(map(str,s)),','.join(map(str,readers)),','.join(map(str,rawkey['F']))]+[','.join(map(str,x[0])) for x in rawkey['pairs']])+'\n'
 path=ROOT/f'generated/solver/{plants[i]}.tsv';path.write_text(line)
 out={'tag':plants[i],'accepted':True,'selected_text':text,'selected_key':key,'classes':[{'plaintext':canon,'source':str(source),'discovered_key_mass':str(weight),'weight':str(weight*source),'hits':5,'witnesses':1}],'stats':{},'seconds':0,'controller_seconds':0,'failure':None,'candidate_sha256':hashfile(path),'all_witnesses_independently_replayed':1}
 save(f'generated/solver/{plants[i]}.output.json',out)
 save(f'generated/solver/{nulls[i]}.output.json',{'tag':nulls[i],'accepted':False,'selected_text':None,'selected_key':None,'classes':[],'stats':{},'seconds':0,'failure':'fixture','stderr':''})
inputfiles=[ROOT/f'generated/solver/{t}.input.json' for t in plants+nulls]+[ROOT/f'generated/evaluator/{t}.answer.json' for t in plants]
outfiles=[ROOT/f'generated/solver/{t}.output.json' for t in plants+nulls]+[ROOT/f'generated/solver/{t}.tsv' for t in plants]
seal('REHEARSE_INPUT_SEAL.json',inputfiles);seal('REHEARSE_OUTPUT_SEAL.json',outfiles)
first=evaluate_one(plants[0],False);firstnull=evaluate_one(nulls[0],True);assert firstnull['no_key']
rows=[]
for i in range(4):
 if i:
  for prefix in ('','compare'):
   for ext in (['.json','.tsv','.input'] if prefix else ['.independent.json','.tsv','.input']):
    src=ROOT/f'generated/posterior/{prefix}{plants[0]}{ext}';dst=ROOT/f'generated/posterior/{prefix}{plants[i]}{ext}'
    if src.exists():shutil.copyfile(src,dst)
  for ext in ('.tsv','.input'):shutil.copyfile(ROOT/f'generated/posterior/{nulls[0]}{ext}',ROOT/f'generated/posterior/{nulls[i]}{ext}')
 a=copy.deepcopy(first);a['tag']=plants[i];b=copy.deepcopy(firstnull);b['tag']=nulls[i];rows.extend([a,b])
save('generated/REHEARSE_ROWS.json',{'rows':rows});assert clean_finalize('REHEARSE',plants,nulls)['plants_success']==4
replay_science(rows,plants,nulls)
# Modify semantic mass and recompute its direct hash; finalizer must still reject.
target=ROOT/f'generated/posterior/{plants[0]}.independent.json';original=target.read_bytes();changed=json.loads(original);changed['weights'][next(iter(changed['weights']))]='7/11';target.write_text(json.dumps(changed))
mut=copy.deepcopy(rows);mut[0]['independent_seal']=hashfile(target)
try:replay_science(mut,plants,nulls);raise AssertionError('semantic mass mutation survived')
except AssertionError as e:
 if str(e)=='semantic mass mutation survived':raise
finally:target.write_bytes(original)
# Recomputed hashes do not authenticate a falsified two-witness certificate.
mut=copy.deepcopy(rows);mut[0]['certificate']['returned_key']['actions'][0][0]=99
try:verify_rows(mut,plants,nulls);raise AssertionError('certificate mutation survived')
except AssertionError as e:
 if str(e)=='certificate mutation survived':raise
save('FULL_REHEARSAL.json',{'status':'PASS','actual_evaluator_exporter_clean_replay_rows':8,'distinct_fixture_packets':2,'plant_reused_four_times':True,'null_reused_four_times':True,'oracle_and_aggregation_match':True,'semantic_mass_with_recomputed_hash_rejected':True,'wrong_certificate_rejected':True,'checkpoint':clock('full_rehearsal_after')})
print('PASS full rehearsal',flush=True)
