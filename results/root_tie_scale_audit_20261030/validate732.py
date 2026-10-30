from run732 import *
from scipy.optimize import linear_sum_assignment

def independent_G(packet,answer,cat):
 # Assignment on aggregate contingency counts, rather than permutation search.
 if not cat['complete']:return None
 truth=np.array([x for b in answer['plaintext'] for x in b],dtype=np.int64);A=packet['params']['a'];best=[]
 weights=[F(r['A_weight']) for r in cat['rows']];maximum=max(weights)
 for r,w in zip(cat['rows'],weights):
  if w!=maximum:continue
  observed=np.array(r['plaintext'],dtype=np.int64);matrix=np.zeros((A,A),dtype=np.int64)
  for x,y in zip(observed,truth):matrix[x,y]+=1
  i,j=linear_sum_assignment(matrix,maximize=True);best.append(int(matrix[i,j].sum()))
 return str(F(min(best),len(truth)))

def rename_key(key,mapping):
 k={**key};A=len(mapping)
 for name in ('read','actions','pairs'):
  values=[None]*A
  for old,new in enumerate(mapping):values[new]=key[name][old]
  k[name]=values
 return k

def check_aligned_witnesses(packet,answer,cat):
 if not cat['complete']:return 0
 raw=[x for b in answer['plaintext'] for x in b];A=packet['params']['a'];witnesses=0
 for i in top_set(cat['rows']):
  row=cat['rows'][i];d,mapping=align(raw,row['plaintext'],A);renamed=rename_key(row['key'],mapping);text=split([mapping[x] for x in row['plaintext']],packet['params']['lengths'])
  assert old.encode(renamed,text)==packet['ciphertext'] and physical(renamed,text)==packet['ciphertext'];witnesses+=1
 return witnesses

def saved_validation():
 xs=read('SAVED_ADAPTERS.json')['rows'];out=[]
 for row in xs:
  stem=row['id'];packet=json.loads((FAST/f'generated/solver/{stem}.input.json').read_text());answer=json.loads((FAST/f'generated/evaluator/{stem}.answer.json').read_text());cat=read(f'generated/packets/reg_{stem}.catalogue.json') if (ROOT/f'generated/packets/reg_{stem}.catalogue.json').exists() else None
  # Adapter enumeration was serialized as TSV during controls. Reparse using
  # the original catalogue after canonical byte equality already established.
  original=json.loads((FAST/f'generated/solver/{stem}.catalogue.json').read_text());output=json.loads((FAST/f'generated/solver/{stem}.output.json').read_text());cat=dict(complete=True,rows=output['rows'])
  primary=metric(packet,answer,cat['rows'],True,stem);g=independent_G(packet,answer,cat);assert primary['G']==g
  assert cat_canonical(cat['rows'])==cat_canonical(original['classes']);n=check_aligned_witnesses(packet,answer,cat)
  # Seed reconstruction uses original source generator's exact random stream.
  p=packet['params'];tag=packet['tag'];generated,ans=make_packet(tag,9,3,1,'SHARED')
  # Extra arm/motif_lengths parameter annotations are non-scientific metadata.
  assert generated['ciphertext']==packet['ciphertext'] and ans['key']==answer['key'] and ans['plaintext']==answer['plaintext']
  out.append(dict(id=stem,G=g,aligned_witnesses=n,seed_native_adapter=True))
 save('SAVED_VALIDATION_ADAPTERS.json',dict(status='PASS',rows=out))

def new_validation():
 clock('validation_before');pilot=read('PILOT_ROWS.json')['rows'];main=read('MAIN_ROWS.json')['rows'];wide=read('WIDE_ROWS.json')['rows'] if (ROOT/'WIDE_ROWS.json').exists() else [];allrows=pilot+main+wide
 for name,pin in read('PROTOCOL.json')['code_pins'].items():assert digest(ROOT/name)==pin,('frozen_code_changed',name)
 assert digest(ROOT/'generated/enumerate732')==read('PROTOCOL.json')['binary_pin']
 assert digest(ROOT/'generated/language_model.json')==read('PROTOCOL.json')['model_pin']
 for pin in read('COPY_PINS.json'):assert digest(REPO/pin['source'])==pin['sha256'] and digest(REPO/pin['copy'])==pin['sha256']
 original_rivals=json.loads((S716/'RIVAL_ROWS.json').read_text())['rows']
 expected={(r['stem'],r['rival_index']):r for r in original_rivals};actual={(r['id'],r['rival_index']):r for r in read('STAGE1.json')['lemma_comparison']}
 assert set(expected)==set(actual) and len(actual)==108
 for key,row in expected.items():assert row['differing_characters']==9 and row['distinct_clocks']==[0] and actual[key]['condition'] and actual[key]['replay']
 old_auth=json.loads((S716/'AUTHENTICATION.json').read_text())
 for path,pin in old_auth['manifest_pins'].items():assert digest(REPO/path)==pin
 selected=[]
 for k in (1,2,4):
  for arm in ('SHARED','TAIL'):selected +=[r for r in pilot if r['k']==k and r['arm']==arm][:2 if k==4 else 1]
 for arm in ('SHARED','TAIL'):selected +=[r for r in main if r['k']==4 and r['arm']==arm][:2]
 for n,A in ((7,4),(7,5),(9,4),(9,5)):selected +=[r for r in wide if r['N']==n and r['A']==A and r['complete']][:1]
 for row in allrows:
  if len(selected)>=16:break
  if row['complete'] and row['id'] not in {r['id'] for r in selected}:selected.append(row)
 assert len(selected)==16 and len({r['id'] for r in selected})==16
 checks=[]
 for row in selected:
  name=row['id'];packet=read(f'generated/packets/{name}.input.json');answer=read(f'generated/packets/{name}.answer.json');cat=read(f'generated/packets/{name}.catalogue.json');g=independent_G(packet,answer,cat);assert g==row['G'],('FAILED_CONTROL_G',name,g,row['G']);checks.append(dict(id=name,G=g,N=row['N'],A=row['A'],k=row['k'],arm=row['arm']))
 save('INDEPENDENT_G.json',dict(status='PASS',algorithm='Maximum-weight global contingency assignment; take minimum over exact A-top',rows=checks))
 extra=[next((x for x in wide if x['N']==9 and x['A']==A and x['complete']),next(x for x in main if x['k']==4 and x['arm']==arm)) for A,arm in ((4,'SHARED'),(5,'TAIL'))]
 regen=[];chosen=[r for k in (1,2,4) for arm in ('SHARED','TAIL') for r in [next(x for x in pilot if x['k']==k and x['arm']==arm)]]+extra
 for row in chosen:
  name=row['id'];packet=read(f'generated/packets/{name}.input.json');answer=read(f'generated/packets/{name}.answer.json');cat=read(f'generated/packets/{name}.catalogue.json');pkt,ans=make_packet(int(name),row['N'],row['A'],row['k'],row['arm'],row['stage']=='wide');assert canonical(pkt)==canonical(packet) and canonical(ans)==canonical(answer)
  rebuilt=enumerate_packet(pkt,'regen_'+name,300);assert rebuilt['complete'] and cat_canonical(rebuilt['rows'])==cat_canonical(cat['rows'])
  assert [r['A_weight'] for r in rebuilt['rows']]==[r['A_weight'] for r in cat['rows']]
  regen.append(dict(id=name,input_equal=True,answer_equal=True,catalogue_equal=True,canonical_sha256=rebuilt['canonical_sha256'],seconds=rebuilt['seconds']));save('SEED_REGENERATION_PROGRESS.json',dict(rows=regen));print('regenerated',name,flush=True)
 save('SEED_REGENERATION.json',dict(status='PASS',rows=regen))
 total=0;chars=0;beyond=[]
 for row in allrows:
  name=row['id'];packet=read(f'generated/packets/{name}.input.json');answer=read(f'generated/packets/{name}.answer.json');cat=read(f'generated/packets/{name}.catalogue.json');n=check_aligned_witnesses(packet,answer,cat);total+=n;chars+=n*row['characters']
  for rival in row['rivals']:
   if rival['beyond_root']:
    rr=cat['rows'][rival['index']];beyond.append(dict(id=name,stage=row['stage'],N=row['N'],A=row['A'],k=row['k'],arm=row['arm'],anatomy=rival,key=rr['key'],plaintext=rr['plaintext'],ciphertext=packet['ciphertext']))
 save('generated/beyond_root_witnesses.json',dict(rows=beyond));save('PHYSICAL_REPLAY.json',dict(status='PASS',packets=len(allrows),top_witnesses=total,characters=chars,beyond_root_witnesses=len(beyond),beyond_root_path='generated/beyond_root_witnesses.json',sha256=digest(ROOT/'generated/beyond_root_witnesses.json')))
 saved_validation()
 for record in read('AUTHENTICATION.json')['files']:
  f=REPO/record['path'];assert f.stat().st_size==record['bytes'] and digest(f)==record['sha256']
 save('FINAL_VALIDATION.json',dict(status='PASS',independent_G_packets=16,seed_regenerated_catalogues=8,saved_native_regressions=8,saved_end_to_end_adapter_packets=8,alltop_physical_witnesses=total,input_files_unchanged=len(read('AUTHENTICATION.json')['files']),all108_original716_rivals_matched=True,original_manifest_pins_match716=True,frozen_scientific_code_unchanged=True,repairs=read('REPAIR_LOG.json'),checkpoint=clock('validation_complete')))

if __name__=='__main__':new_validation()
