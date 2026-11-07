"""Administrative pins, source freshness and frozen synthetic profile protocol."""
from cd1186_common import *
def main():
 clock('stage0_before');old=read(ROOT/'results/letterphase_1180_20261107/DECODER_FREEZE1180.json');pins=[]
 for x in old['code']:
  if Path(x['path']).name in ('lp1180_model.py','lp1180_affine.cpp','lp1180_afpython.py'):
   y=pin(x['path']);assert y['sha256']==x['sha256'];pins.append(y)
 pins += [pin(ROOT/'results/colbeam_1183_20261107'/f)for f in ('COLUMNCARD1183.json','COLUMN_PROTOCOL1183.json','COLUMN_EYE1183.json')]
 inv=read(ROOT/'results/colbeam_1183_20261107/RESERVATION_INVENTORY1183.json');used=set(inv['used_books']);used.update(x['book']for x in read(ROOT/'results/colbeam_1183_20261107/SOURCES1183.json')['books'])
 # Only committed source/reservation metadata, no other result contents.
 meta=subprocess.check_output(['git','ls-files','results/*/SOURCES*.json','results/*/RESERVATIONS*.json'],text=True).splitlines();meta=[p for p in meta if any(re.search(rf'(?:SOURCES|RESERVATIONS){k}\.json$',p)for k in range(1169,1184))]
 def books(x):
  out=set()
  if isinstance(x,dict):
   for k,v in x.items():
    if k in ('book','book_id','pg') and isinstance(v,int):out.add(v)
    if k in ('books','used_books','reserved_books') and isinstance(v,list):out.update(z for z in v if isinstance(z,int))
    out.update(books(v))
  elif isinstance(x,list):
   for v in x:out.update(books(v))
  return out
 rows=[]
 for p in meta:
  x=json.loads(subprocess.check_output(['git','show','HEAD:'+p],text=True));bs=books(x);used.update(bs);rows.append(dict(path=p,books=sorted(bs),committed_metadata_only=True))
 selected=[dict(book=1400,language='EN'),dict(book=11940,language='FI')];assert all(x['book']not in used for x in selected)
 write(R/'RESERVATIONS1186.json',dict(dev=[1186100000,1186100003],nulls=[1186150000,1186150003],gate=[1186400000,1186400003],gate_nulls=[1186450000,1186450003],parent_nulls=[1186300000,1186300003],random_start=1186600000,books=selected,prior_used_books=sorted(used),metadata=rows))
 write(R/'PINS1186.json',dict(start_utc=START.isoformat(),deadline_utc=DEADLINE.isoformat(),packet_sha_metadata_only=SHA,packet_bytes_read=False,readability_rule=RULE,pins=pins,longjob_status='english_kalevala_r0_a27_1172_retry1 running; status command only',restart='Loop restart resumed same run; original window unexpired.'))
 write(R/'PROFILE_PROTOCOL1186.json',dict(bins=[[1,4],[5,8],[9,16],[17,24],[25,36],[37,48]],pair_classes=['same_side','cross_side'],subtrees=['A_A','B_B','A_B'],families=['T0','M1-2','M1-3','M1-6','DK-1','DK-3','DK-10','RK'],replicates_per_language_family=200,power_per_language_family=20,power='Frozen nearest standardized centroid: separately T0 vs each M1 and RK; training 200, fresh20 each language; require >=.8 sensitivity and specificity pooled and per language. Features K, six distance-bin counts, side counts, subtree counts; training pooled standard deviations floor1.',bands='Empirical .005/.995 inverted-CDF, each feature; descriptive finite-sample bands; family profile compatibility requires every nonempty bin/split within marginal bands, not a calibrated joint test.',selection='If POWER_FAIL1186 use r=3. Otherwise after FREEZE1186 choose containing-K M1 minimizing squared standardized distance on six bins (pooled EN/FI means/SD), ties smaller r; no containing r ->3. Before freeze build all r; exposed Stage2 uses r=3 without Eye profile.',T0='Common AF injective clock; K exactly plaintext K.',M1='AF phase=(base(i)+tau[previous plaintext letter])modP, BOS tau=0; tau entries iid uniform0..r-1, numeric phase values; no accumulation.',DK='Shared independent random reader positions and initial deck. Emit card at letter reader, then s independently drawn reusable per-letter transpositions (two distinct uniform sites each). DK-s counts swaps, moving at most2s cards; s=1 cannot be a nonidentity one-card permutation. Explicit operational interpretation of moves s random cards.',RK='Same emit rule, followed by reusable independent uniform S83 per-letter deck permutation.',robustness='T0 form: reuse a common six-letter word plus space at cells12..18,32..38,44..48, then reimpose all public tree/mask constraints; A26 remove spaces before sampling; A30 FI keep åäö. 200each/language applicable. No K/LM conditioning.',source='1183 segmented independent word-boundary suffix at forks; literal mask/shared blocks. Ciphertext mask/tree not conditioned for text-dependent families; mismatch rates reported.',pilot_seeds='main1186600000+10000*arm+1000*language+i; power main+500; robustness1186800000+',Eye='No packet bytes until pushed FREEZE1186. Prior K50 and per-clock receipt numbers already exposed; new distance/pair allocations unexamined.',stage2='Build full AF parameter decoder for r3; exposed NH24 and R on2plants each cap600s; H tau-supplied diagnostic if walls. NH24 supplies first24 letters, naming hidden. No gate unless >=1of2exact at NH24 or R. Fresh C24/C12/R equal600s plants/nulls then >=3/4gate; 98% plus exact legal equivalence and reencryption, allnulls complete not readable.',first_death='Body-major, one-based failed cell=max feasible prefix length+1. Strongest frozen hidden-tau/hidden-naming exact engine; caps UNKNOWN. Eye+6iid+6opening-conditioned controls equal caps, frozen before Eye read.'))
 clock('stage0_complete');checkpoint('stage0 pins seed reservations and synthetic protocol')
if __name__=='__main__':main()
