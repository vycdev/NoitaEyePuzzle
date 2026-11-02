from m62_common import *
from m62_models import *
from m62_source import fetch
from m62_frame import map_packet
from m62_stage_g import run

def pattern(xs):
 seen={};return [seen.setdefault(x,len(seen)) for x in xs]
def facts(ct,pairs):
 return dict(no_adjacent_doubles=all(a!=b for body in ct for a,b in zip(body,body[1:])),symbol_range=all(type(v) is int and 0<=v<83 for body in ct for v in body),shifted_isomorphs=[pattern(ct[b][s:s+n])==pattern(ct[c][t:t+n]) for b,s,c,t,n in pairs])
def main():
 checkpoint('stage2_start');t0=time.monotonic()
 fr=read(R/'PROPOSALS_FREEZE.json');assert sha(R/'PROPOSALS.json')==fr['proposals_sha256'] and sha(ROOT/'scripts/m62_models.py')==fr['model_sha256']
 # These exact book IDs are absent from the source lists explicitly used934–943.
 books=[174,219,103,2814,62,140]
 records=[fetch(b) for b in books]
 write(R/'SOURCES.json',dict(rows=records,excludes_934_943=[120,514,64317,67138,67969,68449,35,36,43,55,46,74,76,1661,1342,345,1260,2701,2591,768,2600,580,968,967,700,13165,13174,9082,13779],fresh_books=True))
 rows=[];controls=[]
 for mi,m in enumerate(IDS):
  checkpoint('stage2_before_model',model=m);cases=[]
  for i,bid in enumerate(books[:4]):
   seed=945000000+100*mi+i;source=map_packet(bid,seed);rng=random.Random(945010000+100*mi+i);key=[rng.randrange(27),rng.randrange(27),rng.randrange(83)];ct=encode(m,key,source['plaintext']);assert decode(m,key,ct)==source['plaintext']
   f=facts(ct,source['pairs']);failed=[name for name in ['no_adjacent_doubles','symbol_range'] if not f[name]]
   if not all(f['shifted_isomorphs']):failed.append('shifted_isomorphs')
   cases.append(dict(book=bid,seed=seed,key=key,ciphertext_sha256=digest(ct),facts=f,failed=failed,labels_seen=len(set(flatten(ct))),occupancy_min=min(collections.Counter(flatten(ct)).get(x,0) for x in range(83)),occupancy_max=max(collections.Counter(flatten(ct)).values()),roundtrip=True))
   # Each fact has a positive witness and a deliberately corrupted negative.
   pos=encode('K1',[1,2,3],source['plaintext']);assert all(facts(pos,source['pairs'])['shifted_isomorphs'])
   bad=[b[:] for b in pos];bad[0][1]=bad[0][0];assert not facts(bad,source['pairs'])['no_adjacent_doubles']
   bad=[b[:] for b in pos];bad[0][0]=83;assert not facts(bad,source['pairs'])['symbol_range']
   b,s,c,t,n=source['pairs'][0];window=pos[c][t:t+n];repeated=[j for j,x in enumerate(window) if window.count(x)>1];bad=[b[:] for b in pos]
   if repeated:
    j=repeated[0];bad[c][t+j]=next(x for x in range(83) if x not in window)
   else:bad[c][t]=window[1]
   assert not facts(bad,source['pairs'])['shifted_isomorphs'][0]
   altered=[b[:] for b in ct];altered[0][0]=(altered[0][0]+1)%83;assert decode(m,key,altered)!=source['plaintext']
   controls.append(dict(model=m,case=i,roundtrip_and_four_fault_checks=True))
  failed=sorted(set(sum([c['failed'] for c in cases],[])))
  rows.append(dict(model=m,label='MECH_INCOMPATIBLE' if failed else 'HARD_FACTS_PASS',failed=failed,cases=cases))
 write(R/'HARD_FACTS.json',dict(rows=rows,controls=controls,whole_83_label_witness={m:len(set(encode(m,[1,2,0],[[0]*83])[0])) for m in IDS[:4]},no_statistical_map_screen=True,near_flatness_is_not_a_hard_claim=True))
 charge('stage2_sources_and_hardfacts',time.monotonic()-t0);checkpoint('stage2_complete',labels={r['model']:r['label'] for r in rows});run('stage2')
if __name__=='__main__':main()
