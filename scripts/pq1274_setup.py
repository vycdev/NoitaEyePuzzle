"""Pin and reproduce POSTDIV1272 without importing its runtime."""
from pq1274_common import *
def run():
 clock('stage0_before')
 dump('START',dict(start_utc=START.isoformat(),limit_seconds=9000,initial_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),free_bytes=shutil.disk_usage(ROOT).free,workers=1,max_processes=2,owned_paths=['scripts/pq1274_*','generated/pq1274/','results/postdivtext_1274_20261110/','notes/POSTDIVTEXT_20261110.md','notes/pending/step1274_IDEAS_ROWS.md','notes/EYE_FACTS.md fact44 and constraint lines'],eye_allowlist=['data/derived/messages.json','results/postdiv_1272_20261110/EYE.json','results/divergence_text_hunt_20261023/PROFILES.json'],no_new_unexamined_eye_prediction=True,no_decoder_or_eye_key_fit=True))
 pins=[]
 for p in read(ROOT/'results/postdiv_1272_20261110/PINS.json'):
  b=subprocess.check_output(['git','show',p['commit']+':'+p['original']],timeout=30)
  assert hashlib.sha256(b).hexdigest()==p['sha256']
  dest=G/'frozen'/Path(p['path']).name;dest.write_bytes(b);pins.append(dict(commit=p['commit'],original=p['original'],**pin(dest)))
 for p in ('scripts/pd1272_common.py','scripts/pd1272_controls.py','results/postdiv_1272_20261110/KNOWN_KEY.json','results/postdiv_1272_20261110/EYE.json','results/postdiv_1272_20261110/SOURCES.json'):
  b=subprocess.check_output(['git','show','90aa15e1e:'+p],timeout=30);assert b==(ROOT/p).read_bytes();pins.append(dict(commit='90aa15e1e',**pin(ROOT/p)))
 dump('PINS',pins)
 x=read(ROOT/'data/derived/messages.json')['messages'];ct=[x[k]['values'][1:] for k in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]
 assert list(map(len,ct))==L and all(lcp(ct[i],ct[j])==l for i,j,l in PAIRS)
 assert statistic(ct)==[12,29,4]
 prior=read(ROOT/'results/postdiv_1272_20261110/EYE.json')
 cells=[dict(i=i,j=j,pair=[NAMES[i],NAMES[j]],position=t,distance=t-l,L=l,glyph=ct[i][t],dedup=(i,j,l) in DEDUP,H16=t<l+16) for i,j,l in PAIRS for t in range(l,min(L[i],L[j])) if ct[i][t]==ct[j][t]]
 assert [(c['i'],c['j'],c['position']) for c in cells]==[(c['i'],c['j'],c['t']) for c in prior['agreements']]
 dump('EYE',dict(statistics=statistic(ct),denominators=[80,576,64],dedup=DEDUP,aligned_postdiv_agreements=cells,input_pin=pin(ROOT/'data/derived/messages.json'),framing='Zero-based body position0 is original c1, marker removed, header retained'))
 ns=dict(globals());defs(ROOT/'scripts/pd1272_controls.py',{'source'},ns)
 oldcor=corpora(ROOT/'results/postdiv_1272_20261110/SOURCES.json');kf=key_factory();old=read(ROOT/'results/postdiv_1272_20261110/KNOWN_KEY.json')['rows'][0]
 pt=ns['source'](oldcor[old['language']][old['book_index']],old['seed'],old['model'])
 deck,moves,_=kf(old['law'],old['seed']+10**10*(['C0nd','L1249','W4','W8','W16'].index(old['law'])+1))
 cc=encode(pt,deck,moves)
 assert statistic(cc)[:2]==[old['primary'],old['raw16']]
 curve=[sum(l+d<min(L[i],L[j]) and cc[i][l+d]==cc[j][l+d] for i,j,l in DEDUP) for d in range(max(L))]
 assert curve==old['curve'] and cc==physical(pt,deck,moves)
 exact_hash=hashlib.sha256(json.dumps([pt,deck,moves,cc]).encode()).hexdigest()
 checks=[]
 for k in range(5):
  lang='en' if k%2==0 else 'fi';model='P' if k<2 else 'T';seed=1274000000000+k
  pt=ns['source'](oldcor[lang][k%2],seed,model);deck,moves,meta=kf(LAWS[k%4],seed+10**9)
  cc,states=encode(pt,deck,moves,True);assert physical(pt,deck,moves)==cc
  same=unequal=agrees=0
  for i,j,l in PAIRS:
   for t in range(l,min(L[i],L[j])):
    a,b=pt[i][t],pt[j][t];di,dj=states[i][t],states[j][t];y=cc[i][t];s=inverse(di)[y]
    assert s==3*a
    # Reader bridge J_ab swaps the two readers (identity if equal).
    s=3*b if s==3*a else 3*a if s==3*b else s
    image=dj[s];assert image==cc[j][t]
    assert (image==y)==(cc[i][t]==cc[j][t])
    if cc[i][t]==cc[j][t]:agrees+=1
    if a==b:
     assert (dj[inverse(di)[y]]==y)==(cc[i][t]==cc[j][t]);same+=1
    elif cc[i][t]==cc[j][t]:unequal+=1
  checks.append(dict(seed=seed,language=lang,model=model,law=LAWS[k%4],physical=True,same_letter_fixed_point_checks=same,all_reader_bridge_checks=3611,agreements=agrees,unequal_letter_agreements=unequal))
 dump('STAGE0',dict(passed=True,eye=[12,29,4],leave_E1_W1_out='4/64',known_1272_plant=dict(seed=old['seed'],law=old['law'],statistics=statistic(cc) if False else [old['primary'],old['raw16']],source_key_ciphertext_hash=exact_hash,full_curve_exact=True,physical_exact=True),five_new_plants=checks,relation='R_ab=D_j J_ab D_i^-1 fixes emitted card iff ciphertext agrees; when a=b, J_ab=I and this is the bare deck relabelling. Unequal-letter agreements must not be claimed bare fixed points.'))
 clock('stage0_checkpoint',passed=True)
if __name__=='__main__':run()
