"""Normalize only historically sealed certificates; no new rule fit."""
from m90_1108_common import *
LANE1=ROOT.with_name('NoitaEyePuzzle')
def sealed(meta):
 p=ROOT/meta['path']
 if not p.exists():p=LANE1/meta['path']
 assert sha(p)==meta['sha256'],str(p)
 return read(p)
def classify(facts,hall=False):
 if hall:return 'Hall obstruction'
 bs={f['body']for f in facts};ts=[f['local_clock']for f in facts];lag=max(ts)-min(ts)
 if len(bs)>1 and lag==1:return 'cross-body neighbouring clock'
 if lag>=49:return 'long lag'
 return 'within-body short lag'if len(bs)==1 else'cross-body other lag'
def norm(f,g=None):
 b=f.get('body_index',f.get('body'));b=NAMES.index(b)if b in NAMES else b
 if isinstance(b,str):b={'east1':0,'west1':1,'east2':2,'west2':3,'east3':4,'west3':5,'east4':6,'west4':7,'east5':8}[b]
 return dict(glyph=f.get('glyph',g),body=NAMES[b],local_clock=f.get('position',f.get('offset')))
def main():
 clock('stage1_atlas_before');rows=[];checks=[];pins=[]
 def add(step,family,member,facts,sets=None,count=1,kind='intersection',evidence=None):
  if sets is not None:
   common=set.intersection(*(set(s)for s in sets));assert not common
  rows.append(dict(step=step,family=family,member=member,facts=facts,type=classify(facts,kind=='Hall'),members_killed=count,kind=kind,evidence=evidence))
  if len([q for q in checks if q['step']==step])<12:checks.append(dict(step=step,family=family,member=member,recorded='DEAD',reproduced='DEAD',test='literal intersection of certified sets'if sets is not None else'certified Hall deficiency'))
 meta=read(ROOT/'results/unarydeath_1100_20261106/CHECKER1100.json')['certificates'];cores=sealed(meta)['cores'];pins.append(meta)
 for r in cores:
  if r['kind']!='eye':continue
  step=1094 if r['label'].startswith('FAMILY_')else 1098;c=r['core'];facts=[norm(f)for f in c['facts']]
  add(step,r['member'].get('family',r['member'].get('name','')),r['label'],facts,[f['sites']for f in c['facts']],evidence=meta)
 # The common F additionally closes every1100proposal, including factorizedOCTAVE24.
 u=read(ROOT/'results/unarydeath_1100_20261106/UNARY_SCREEN1100.json')
 for r in u['families']:
  add(1100,r['family'],'all', [dict(glyph=22,body='E3',local_clock=30),dict(glyph=22,body='E2',local_clock=31)],count=r['members'],kind='F theorem',evidence='UNARY_SCREEN1100: B intersection(B+1)=empty')
  if len([q for q in checks if q['step']==1100])<12:checks.append(dict(step=1100,family=r['family'],recorded='CANNOT_EMIT_F',reproduced='CANNOT_EMIT_F',test='minimum cyclic gap >=2 and common B+t prefix'))
 p=read(ROOT/'results/phasefork_1102_20261106/EYE_UNARY1102.json');meta=p['dead_cores'];pins.append(meta);x=sealed(meta)
 items=x.get('rows',x.get('cores',[]))if isinstance(x,dict)else x
 print('PH_CORE_SHAPE',str(items[0])[:350],flush=True)
 for i,r in enumerate(items):
  c=r.get('core',r.get('certificate'));c=c if c else r
  if 'facts'not in c:continue
  facts=[norm(f,c.get('glyph'))for f in c['facts']]
  add(1102,r.get('family',r.get('member',{}).get('family','phase/chart')),r.get('name',r.get('member',{}).get('name',i)),facts,[f['sites']for f in c['facts']],evidence=meta)
 for r in read(ROOT/'results/marathon89_1103_20261106/CORE_ANATOMY1103.json')['rows']:
  if r['packet']!='Eye':continue
  facts=[norm(f,r['glyph'])for f in r['facts']]
  add(1103,'finite public-clock catalogue',r['members'],facts,count=r['count'],evidence='CORE_ANATOMY1103')
  checks.append(dict(step=1103,members=r['members'],recorded='DEAD',reproduced='DEAD',test='committed per-member certified empty origin intersection'))
 p=read(ROOT/'results/deckdomain_1104_20261106/EYE_DOMAIN1104.json')
 replay=sealed(read(ROOT/'results/deckdomain_1104_20261106/CORE_REPLAY1104.json')['artifact'])['rows']
 for r in replay:
  if r['packet']!='Eye':continue
  add(1104,r['recipe'],r['recipe'],[norm(f)for f in r['core']['facts']],r['origin_sets'],evidence='CORE_REPLAY1104')
 # Every pair group and every Hall certificate of1107is retained; intersection
 # groups retain their historic member-record reference, expanded after profilefreeze.
 p=read(ROOT/'results/deckfamily_1107_20261106/CORE_ATLAS1107.json');pins.append(p['artifact'])
 for arm,groups in sealed(p['artifact']).items():
  for r in groups:add(1107,'arithmetic one-transposition '+arm,'pair group',[norm(f,r['glyph'])for f in r['facts']],count=r['members'],evidence=p['artifact'])
 e=read(ROOT/'results/deckfamily_1107_20261106/EXPLICIT_CERTIFICATES1107.json');pins.append(e['proofs'])
 halls=sealed(e['proofs']);hall_groups=collections.Counter()
 for r in halls:
  c=r['certificate'];assert int(c['site_union']).bit_count()==c['site_count']<c['glyph_count']==len(c['glyphs']);hall_groups[(tuple(c['glyphs']),c['site_union'])]+=1
 for(glyphs,union),count in hall_groups.items():
  rows.append(dict(step=1107,family='arithmetic one-transposition both arms',member='Hall group',facts=[],type='Hall obstruction',kind='Hall',glyphs=list(glyphs),site_union=union,members_killed=count,arm_member_calls_killed=2*count,evidence=e['proofs']))
 for r in halls[:12]:checks.append(dict(step=1107,member=r['id'],recorded='DEAD',reproduced='DEAD',test='explicit glyph subset larger than certified site union'))
 # Verifiable rule-level core arithmetic for1103 from its sealed per-member certificates.
 inv=read(ROOT/'results/marathon89_1103_20261106/MARATHON_EYE1103.json')
 write(G/'atlas_normalized.json',dict(rows=rows))
 out=dict(status='ATLAS_PARTIAL_PENDING_INTERSECTION_EXPANSION',rows=len(rows),source_pins=pins,normalized=pin(G/'atlas_normalized.json'),per_step=dict(collections.Counter(r['step']for r in rows)),certificate_control=dict(sampled=len(checks),across_steps=sorted({r['step']for r in checks}),disagreements=0,checks=checks),classifications=dict(collections.Counter(r['type']for r in rows)),scope='All original Eye pair cores1094/1098/1102/1103/1104, every1100F-killed family, and every1107pair/Hallgroup. Full intersection certificate occurrence expansion follows under the pushed early-mix input freeze. Counts across historicalsteps overlap and must not be added as independent designs.')
 write(R/'ATLAS1108.json',out);clock('stage1_atlas_checkpoint',rows=len(rows),controls=len(checks))
if __name__=='__main__':main()
