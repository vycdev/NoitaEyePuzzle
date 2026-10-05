"""Independent replay/audit of the new public-text variable-unit calibration."""
import hashlib,json,math,re,unicodedata
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]; HERE=Path(__file__).resolve().parent
DRIVER=ROOT/'scratch/variable_unit_natural_calibration_v2/run.py'
SOLVER=ROOT/'scripts/variable_unit_source_search.py'
PG=ROOT/'scripts/homophonic_source_screen.py'
REFS={
 'EN':('data/reference_texts/kalevala_english_pg5186.txt','e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017','ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
 'FI':('data/reference_texts/kalevala_finnish_pg7000.txt','23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631','ABCDEFGHIJKLMNOPQRSTUVWXYZÃ…Ã„Ã–')}
LENS=[98,102,117,101,136,123,118,119]
def sha(b):return hashlib.sha256(b).hexdigest()
def save(path,obj):
 with Path(path).open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
def marker():
 sources={str(p.resolve().relative_to(ROOT)).replace('\\','/'):sha(p.read_bytes()) for p in (Path(__file__),DRIVER,SOLVER,PG)}
 m={'schema':'variable-unit-natural-independent-audit-started-v1','sources':sources,
 'expected_public_references':{k:{'path':v[0],'sha256':v[1]} for k,v in REFS.items()},
 'producer_artifacts':['scratch/variable_unit_natural_calibration_v2/EN_result.json','scratch/variable_unit_natural_calibration_v2/FI_result.json'],
 'frozen_recipe':{'normalization':'strip exact single PG envelope; NFC; uppercase; NFC; retain only exact configured alphabet','fit_prefix_fraction':0.60,'ngram_counts':'overlapping; sort descending count then lexicographic','dictionary':'duplicate each alphabet singleton twice; remaining slots floor(rem/2) bigrams, remainder trigrams','window':'8000 chars at floor(0.65*N)','lengths':LENS,'starts':'first 257; each later previous end +17','plant':'longest matching dictionary unit then lowest eligible label; no adjacent same label; fail without adjustment','expected_result':'EN 4613 nodes, 65 used key labels; FI 1703 nodes, 49 used key labels; eight exact plaintexts each; alternate valid offsets permitted'},
 'scope':'Public-reference replay and returned-witness verification only; no Eye input.'}
 save(HERE/'STARTED.json',m);return m
def pg_body(s):
 a=list(re.finditer(r'^\*\*\* START OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$',s,re.M));b=list(re.finditer(r'^\*\*\* END OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$',s,re.M))
 if len(a)!=1 or len(b)!=1 or a[0].end()>=b[0].start():raise ValueError('bad PG envelope')
 return s[a[0].end():b[0].start()]
def normalize(raw,alphabet):
 t=unicodedata.normalize('NFC',raw).upper();t=unicodedata.normalize('NFC',t)
 return ''.join(c for c in t if c in alphabet)
def units_for(train,alphabet):
 singles=[c for c in alphabet for _ in range(2)];rem=83-len(singles);nb=rem//2;nt=rem-nb
 def rank(n):
  cnt=Counter(train[i:i+n] for i in range(max(0,len(train)-n+1)))
  return sorted(cnt,key=lambda x:(-cnt[x],x))
 bi=rank(2)[:nb];tri=rank(3)[:nt]
 if len(bi)!=nb or len(tri)!=nt:raise ValueError('insufficient ngrams')
 return singles+bi+tri,{'singletons':singles,'bigrams':bi,'trigrams':tri}
def plant(window,units):
 bylen={n:{} for n in (1,2,3)}
 for lab,u in enumerate(units):bylen[len(u)].setdefault(u,[]).append(lab)
 bodies=[];texts=[];starts=[];ends=[];used=[];cursor=257;prev_end=None
 for n in LENS:
  if prev_end is not None:cursor=prev_end+17
  p=cursor;body=[];out=[];last=None
  for _ in range(n):
   options=[]
   for w in (3,2,1):
    u=window[p:p+w]
    if len(u)==w and u in bylen[w]:
     avail=[x for x in bylen[w][u] if x!=last]
     if avail:options.append((w,min(avail),u))
   if not options:return {'failed':True,'at':p,'body_index':len(bodies),'emitted':len(body)}
   w,lab,u=max(options,key=lambda x:(x[0],-x[1]));body.append(lab);out.append(u);p+=w;last=lab
  bodies.append(body);texts.append(''.join(out));starts.append(cursor);ends.append(p);used.append(sorted(set(body)));prev_end=p
 return {'bodies':bodies,'plaintexts':texts,'starts':starts,'ends':ends,'used_labels':used}
def audit_lang(lang,marker_record):
 rel,digest,alphabet=REFS[lang];blob=(ROOT/rel).read_bytes();actual=sha(blob)
 if actual!=digest:raise ValueError(f'{lang} reference digest mismatch {actual}')
 raw=blob.decode('utf-8','strict');body=pg_body(raw);normalized=normalize(body,alphabet)
 n=len(normalized);train_end=math.floor(.6*n);start=math.floor(.65*n);window=normalized[start:start+8000]
 if len(window)!=8000:raise ValueError('short window')
 units,parts=units_for(normalized[:train_end],alphabet);planting=plant(window,units)
 if planting.get('failed'):raise ValueError(f'plant failed {lang}: {planting}')
 result_path=ROOT/f'scratch/variable_unit_natural_calibration_v2/{lang}_result.json'
 record=json.loads(result_path.read_text(encoding='utf-8-sig'))
 if record.get('language')!=lang:raise ValueError('wrong language artifact')
 if record.get('reference',{}).get('sha256')!=actual or record.get('reference',{}).get('bytes')!=len(blob):raise ValueError('result source binding mismatch')
 if record.get('normalized_length')!=n or record.get('training_chars')!=train_end or record.get('window_start_in_normalized_text')!=start or record.get('window_chars')!=8000:raise ValueError('normalization/window metadata mismatch')
 if record.get('dictionary')!=units or record.get('dictionary_parts')!=parts:raise ValueError('dictionary differs')
 dh=sha(json.dumps(units,ensure_ascii=False,separators=(',',':')).encode())
 if record.get('dictionary_sha256')!=dh:raise ValueError('dictionary hash mismatch')
 gotplant=record.get('plant',{});sr=record.get('solver_result',{})
 if gotplant.get('status')!='PLANTED' or gotplant.get('bodies')!=planting['bodies'] or gotplant.get('plaintexts')!=planting['plaintexts'] or gotplant.get('starts')!=planting['starts'] or gotplant.get('ends')!=planting['ends'] or gotplant.get('used_labels')!=planting['used_labels']:raise ValueError('reconstructed deterministic plant mismatch')
 if sr.get('status')!='MATCHED_FINITE_SOURCE':raise ValueError('solver not finite-source match')
 key={int(k):v for k,v in sr['key'].items()};places={int(k):v for k,v in sr['placements'].items()}
 observed_labels=set(c for b in planting['bodies'] for c in b)
 if len(key)!=len(sr['key']) or set(key)!=observed_labels:raise ValueError('returned key coverage differs from exactly observed labels')
 if len(places)!=8 or set(places)!=set(range(8)):raise ValueError('placement coverage')
 decoded=[''.join(key[c] for c in b) for b in planting['bodies']]
 for i,(bodycodes,text) in enumerate(zip(planting['bodies'],decoded)):
  lo,hi=places[i]
  if hi-lo!=len(text) or not (0<=lo<hi<=8000) or window[lo:hi]!=text:raise ValueError(f'literal returned witness invalid body {i}')
  if text!=planting['plaintexts'][i]:raise ValueError(f'returned text not exact planted text body {i}')
 if record.get('recovered_plaintexts')!=decoded or record.get('recovered_plaintexts_exact') is not True:raise ValueError('saved decoded bodies differ')
 if record.get('planted_key_exact_on_used_labels') is not True:raise ValueError('planted key metric false')
 if record.get('planted_offsets_exact') is True and places!={i:[planting['starts'][i],planting['ends'][i]] for i in range(8)}:raise ValueError('claimed exact offsets invalid')
 expected_nodes={'EN':4613,'FI':1703}[lang];expected_used={'EN':65,'FI':49}[lang]
 if sr.get('nodes')!=expected_nodes or len(set(c for b in planting['bodies'] for c in b))!=expected_used:raise ValueError('node/used-key-count mismatch')
 if record.get('status')!='MATCHED_FINITE_SOURCE':raise ValueError('unexpected result top status')
 return {'language':lang,'reference_sha256':actual,'reference_bytes':len(blob),'normalized_length':n,'training_chars':train_end,'window_start':start,'window_chars':len(window),'alphabet_codepoints':len(alphabet),'dictionary_entries':len(units),'dictionary_sha256':dh,'singleton_entries':len(parts['singletons']),'bigram_entries':len(parts['bigrams']),'trigram_entries':len(parts['trigrams']),'all8_planted_bodies_reconstructed':True,'all8_literal_window_witnesses_verified':True,'returned_key_label_coverage':len(key),'actually_used_label_coverage':expected_used,'solver_nodes':sr['nodes'],'valid_returned_offsets':places,'planted_offsets':planting['starts'],'returned_offsets_equal_planted':places=={i:[planting['starts'][i],planting['ends'][i]] for i in range(8)},'result_sha256':sha(result_path.read_bytes()),'scope_limit':'One shared natural-source 8000-character window per language; 65/49 used labels and full 83-entry key returned. This is not full-corpus coverage or recovery evidence for all 83 labels.'}
def main():
 m=marker() # exclusive audit settings/source hashes before corpus read/hash
 out={'schema':'variable-unit-natural-independent-audit-v1','status':'PASS','started_sha256':sha((HERE/'STARTED.json').read_bytes()),'sources':m['sources'],'languages':[audit_lang('EN',m),audit_lang('FI',m)],'scope':'Independent public-source normalization, dictionary, plant, key, plaintext, and literal-placement verification; no Eye input.'}
 save(HERE/'result.json',out)
 print(json.dumps({'status':out['status'],'languages':[{k:x[k] for k in ('language','solver_nodes','actually_used_label_coverage','all8_literal_window_witnesses_verified')} for x in out['languages']]}))
if __name__=='__main__':main()
