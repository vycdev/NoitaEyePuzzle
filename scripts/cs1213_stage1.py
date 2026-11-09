"""Sound sub-lock relaxations; exposed necessary-filter tests only."""
from cs1213_common import *
from cs1213_models import designs,draw,encode
from cs1213_serialize import serialize
MODES={'PUBLIC_RANK_ONLY':128,'BODY_CHARTS_ONLY':2048,'ALIGN_ONLY':256,'OFFSET_MENU_ONLY':512,'DETENT_MULTIPLIER_ONLY':1024,'DETENT_CHANGES_1':4096,'DETENT_CHANGES_2':8192,'DETENT_CHANGES_4':16384,'DETENT_FULLY_FREE':32,'A27_ONE_EXTRA_IMAGE':32768,'AF_ONE_EXTRA_SITE':65536}
def prep():
 clock('stage1_start');assert read(R/'SOURCES1213.json')['status']=='VALIDATED'
 src=ROOT/'generated/pfx1209/inputs';names=['Eye_PFXWORD7']+[f'Eye_{d}_parent{i}'for d in('PFXWORD7','PFXCOUNT7')for i in range(4)];packets={n:read(src/(n+'.json'))for n in names};write(G/'inputs/core_packets.json',packets)
 rows=[];ss=[];c=designs(2)[0]
 for i in range(200):
  seed=1213000000+i;rng=random.Random(seed);pt=[[rng.randrange(27)for _ in range(n)]for n in L];k,s=draw(seed+9000000,c);ct=encode(c,k,s,pt)
  for name,mode in MODES.items():
   ss.append(str(mode)+'\n'+serialize(dict(config=c,ct=ct,supplied=k,sigma=s),30));rows.append(dict(case=i,mode=name))
 write(G/'answers/necessity_index.json',rows);(G/'inputs/necessity.txt').write_text(str(len(ss))+'\n'+''.join(ss))
 dump('SUBLOCK_PROTOCOL1213',dict(utc=utc(),variants=MODES,n_host_plants=200,n_packets=9,outer_AF_tuples=6533760,first_death='Body-major global cell index1..1027; 1028 means no complete rejection. Complete prefix scans required for exact earliest death; a cap gives no exact value.',filter_scope='Necessary projections, not full legal keys. Detent ladder retains a starting v shared with prefix, computes exact bounded-change paths for each repeated glyph separately, unions paths and enforces shared domains/Hall; different glyphs may use different paths, which is a necessary relaxation. Extra-image/site variants project one extra underlying site per body independently for each glyph; equality of that extra site across glyphs is forgotten. Both image sub-locks have the same projected mask because full AF already fixes27sites. Rank removal forgets post49 rank-image constraints; body-chart removal retains independent post naming/Hall per body and common prefix naming.',no_DFA_search=True,prior_exposure='Already-exposed Eye plus8sealed1209parents. Selection exposure, not a decode.',smallest_preference='One-change detent before2/4/free; narrow chart/phase law before coarse group; prefer Eye-survives/atleast4parentsreject or Eye-more-survivors-than-allparents.'))
 return packets

def run():
 clock('stage1');m=wave([('build_core',['/usr/bin/clang++','-O3','-std=c++17',str(ROOT/'scripts/cs1213_core.cpp'),'-o',str(G/'core')],120)],'core_build');assert m['build_core']['returncode']==0
 packets=prep();resources=wave([('necessity',[str(G/'core'),str(G/'inputs/necessity.txt'),str(G/'outputs/necessity.jsonl'),'-1'],240)],'necessity');assert resources['necessity']['returncode']==0
 outs=[json.loads(s)for s in(G/'outputs/necessity.jsonl').read_text().splitlines()];idx=read(G/'answers/necessity_index.json');assert len(outs)==len(idx);assert all(o['surviving_tuples']==1 for o in outs)
 dump('NECESSITY1213',dict(utc=utc(),status='PASS',checks=len(outs),plants=200,variants=len(MODES),index=pin(G/'answers/necessity_index.json'),outputs=pin(G/'outputs/necessity.jsonl')))
 # A prospective rate probe on the exposed Eye, counted as Stage1 selection.
 jobs=[]
 for label,mode in MODES.items():
  ip=G/f'inputs/Eye_{label}.txt';ip.write_text(serialize(packets['Eye_PFXWORD7'],35));jobs.append(('probe_'+label,[str(G/'core'),str(ip),str(G/f'outputs/probe_{label}.json'),str(mode),'4096'],40))
 wave(jobs,'sublock_rate_probes');clock('stage1_probes_complete')
if __name__=='__main__':run()
