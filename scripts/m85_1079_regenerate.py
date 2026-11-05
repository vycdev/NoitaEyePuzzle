"""Synthetic-only byte replay from frozen local public books; no Eye access."""
from m85_1079_common import *
from m85_1079_models import encode,KEPT
from m85_1079_nulls import source_join,make_null,plaintext
from m85_1079_fold_model import forward
from m85_1079_campaign import seeds

def encoded_sha(obj):return hashlib.sha256((json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()).hexdigest()
def main():
 clock('stage6_synthetic_seed_replay_start');checks=[]
 for path in sorted(R.glob('*_INPUT_SEAL1079.json')):
  seal=read(path);m=seal['machine'];mode=seal['mode'];stage=seal['cohort'];sources=read(ROOT/seal['sources']['path'])['books']
  for row,b in zip(seal['cases'],sources):
   ss=seeds(m,mode,stage)+row['i'];assert ss==row['seed'];rng=random.Random(ss);key=rng.randrange(531360 if m=='FOLDMOB'else 83);corpus=(ROOT/b['normalized']['path']).read_text();assert sha(ROOT/b['normalized']['path'])==b['normalized']['sha256']
   if m=='FOLDMOB':pt,prov=plaintext(ss,corpus)
   else:pt,prov=source_join(m,key,ss,corpus)
   if mode=='free':sig=list(range(83));random.Random(ss+3000).shuffle(sig);aff=None
   else:aff=[rng.randrange(1,83),rng.randrange(83)];sig=[(aff[0]*y+aff[1])%83 for y in range(83)]
   ct=forward(key,pt,sig)if m=='FOLDMOB'else encode(m,key,pt,sig)
   if m=='FOLDMOB':pi=list(range(83));random.Random(ss+1000).shuffle(pi);null=[[pi[y]for y in r]for r in ct];cert=dict(law='Retained1077commonuniform83glyphpermutation, affine naming only',permutation=pi)
   else:null,cert=make_null(m,ct,ss+1000,truth=pt)
   ans=dict(key=key,naming=sig,affine=aff,plaintext=pt,book=b['book'],source_provenance=prov)
   for role,obj in [('plant',dict(ciphertext=ct)),('answer',ans),('null',dict(ciphertext=null)),('null_certificate',cert)]:assert encoded_sha(obj)==row[role]['sha256'],(m,mode,stage,row['i'],role)
   checks.append(dict(machine=m,mode=mode,cohort=stage,i=row['i'],book=b['book'],seed=ss,all4artifacts_byte_identical=True))
 write(R/'SEED_REPLAY1079.json',dict(cases=checks,plants=len(checks),artifacts=4*len(checks),eye_inputs_or_answers_opened=False,command='python scripts/m85_1079_regenerate.py',scope='Regenerate own frozen synthetic plants, answers, nulls and null certificates from unchanged normalized public source bytes and1079seeds. No network or original Eye input read.'))
 clock('stage6_synthetic_seed_replay_complete',plants=len(checks));checkpoint('verify frozen synthetic seed replay byte for byte')
if __name__=='__main__':main()
