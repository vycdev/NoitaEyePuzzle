"""S2c on the frozen CARRY1212 and M1-6/A30 1208 puzzle hosts."""
from cs1221_campaign import *
import functools,unicodedata
ns=globals().copy();defs(ROOT/'scripts/sk1205_model.py',{'config','rankmap','site','legal','encode','draw','ties_hold','check'},ns)
config_old,site_old,encode_old,draw_old,check_old=[ns[x]for x in('config','site','encode','draw','check')]
defs(ROOT/'scripts/sk1208_run.py',{'native_text'},ns)
serialize_old=ns['native_text']
# Use the same bounded/reaping controller with only serializer and binary changed.
s=(ROOT/'scripts/cs1221_engine.py').read_text();node=next(n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)and n.name=='wave');code=ast.unparse(node).replace('def wave(','def legacy_wave(').replace('cert = copy_certificate(spec)','cert = None').replace('native_text(spec, cap)',"serialize_old(spec | dict(seconds=cap))").replace("str(G / 'solver')","str(G / ('legacy_m16' if spec['config']['host']=='M1-6' else 'legacy_host'))")
exec(compile(code,'owned_legacy_controller','exec'),globals())

def root_legacy(c,ct):
 """Sound deliberately coarse screen: union all legal site parameters per cell.
 The unknown multiplier spans every nonzero residue and all83shifts are legal;
 at each letter/clock this already spans all83raw sites. Bijective rank/body
 charts preserve the full image. Therefore unary/Hall returns all83names.
 This says nothing about joint mechanics or chronological legality.
 """
 tick=time.monotonic();assert c['multipliers']==list(range(1,83))and c['shifts']==list(range(83));return dict(status='SURVIVES',seconds=time.monotonic()-tick,relaxation='Per-cellmechanicalunions=all83; identity83nameHallwitness',complete_legal_witness=False,copy_map_precheck='No fixed offset-independent chart relation is inferred for this phase/rank host; CARRY previous state also crosses bodies. S2c ties are enforced by exact native solver.')

def main():
 clock('stage5_legacy');pins=read(ROOT/'results/skelr_1205_20261108/BUILD_PINS1205.json')['files'];compile=[]
 for source,binary in [('scripts/sk1205_m16.cpp','legacy_m16'),('scripts/sk1205_host.cpp','legacy_host')]:
  pp=next(p for p in pins if p['path']==source);assert pin(ROOT/source)==pp;z=run(['clang++','-O3','-std=c++17',source,'-o',str(G/binary)],'compile_'+binary);assert z['code']==0;compile.append(z)
 hosts=[('CARRY1212',read(ROOT/'results/skelr3_1208_20261108/DECODER_FREEZE1208.json')['model']),('M1-6_1208',config_old('M1-6')),('A30_1208',config_old('A30'))];ctrl=[]
 for j,(name,c)in enumerate(hosts):
  lang=('EN','FI','FI')[j];book=next(x['book']for x in read(R/'SOURCES1221.json')['books']if x['language']==lang and x['role']=='contrast');pt,_=source_packet(lang,1221700000+j,mode='A30'if c['alphabet']==30 else'A27',book=book);k,sigma=draw_old(c,1221701000+j);ct=encode_old(c,k,sigma,pt);assert ties_hold(pt,SK);tag='legacycontrol_'+name;oo=legacy_wave([(tag,dict(config=c,ct=ct,supplied=k,tau=k['tau'],sigma=sigma,ties=SK,crib=pt),30)],tag);o=oo[tag];assert o['status']=='SAT';check_old(o,c,ct,SK);ctrl.append(dict(name=name,status='PASS',correct=1027,seconds=o['seconds']))
 dump('LEGACY_CONTROLS1221',dict(rows=ctrl,compiles=compile))
 freeze=dict(utc=utc(),hosts=[dict(name=n,config=c)for n,c in hosts],skeleton=pin(R/'SKELETON1221.json'),native_sources=[p for p in pins if p['path'].startswith('scripts/')],binary=[pin(G/n)for n in('legacy_m16','legacy_host')],serializer=pin(ROOT/'scripts/sk1208_run.py'),runner=pin(Path(__file__)),controls=pin(R/'LEGACY_CONTROLS1221.json'),cap_seconds=1800,parents=2,gate_credit=False,purpose='Owner-authorized exact legality tail only, not a new recovery-gatepass',root='Soundunary/Hallrelaxation; fullpercellmechanicalunions; no fixedchartcopytheoremforAFhosts',Eye_exposure='OriginalEyeonlyafterthisfreezeispushed;allninegeometryandS2cauditdisclosed');dump('LEGACY_FREEZE1221',freeze);checkpoint('stage5 push frozen CARRY M1-6 A30 S2c legality calls');pushed('LEGACY_FREEZE1221')
 from cs1221_audit import load_packets
 ct=load_packets()[0][1];prs=[read(ROOT/x['packet']['path'])['ct']for x in read(R/'PARENTS1221.json')['rows'][:2]];rows=[]
 for name,c in hosts:
  r=root_legacy(c,ct);parentroots=[root_legacy(c,p)for p in prs];tag='legacyEye_'+name;entries=[(tag,dict(config=c,ct=ct,ties=SK),1800)]+[(f'legacyparent_{name}_{j}',dict(config=c,ct=p,ties=SK),1800)for j,p in enumerate(prs)];oo=legacy_wave(entries,tag);o=oo[tag];check_old(o,c,ct,SK);rr=dict(name=name,root=r,parent_roots=parentroots,Eye=location(o),parents=[location(oo[f'legacyparent_{name}_{j}'])for j in range(2)],readable=False)
  for j,p in enumerate(prs):check_old(oo[f'legacyparent_{name}_{j}'],c,p,SK)
  if o['status']=='SAT':
   # The scalar physical model fully checks all glyphs, then A27v3 is used
   # on A27; A30diacritics are transliterated with the frozen normalization.
   abc=c['source_order'];pt27=[[ABC.index(unicodedata.normalize('NFKD',abc[a]).encode('ascii','ignore').decode())for a in row]for row in o['plaintext']];ft=score(pt27);rr.update(features=ft,readable=bool(ft['accepted_v3']),exact_text='\n'.join(''.join(abc[a]for a in row)for row in o['plaintext']))
   dump('ALERT_LEGACY1221_'+name,rr)
   if rr['readable']:
    p=ROOT/'notes/COPYSPAN_20261109.md';p.write_text('**READABLE EYE CANDIDATE**\n\n'+rr['exact_text']+'\n\n'+p.read_text());checkpoint('readablelegacyEyestop');raise SystemExit('READABLE_EYE_STOP')
  if o['status']=='CAPPED':dump('REQUEST_DRAFT_1221',dict(submitted=False,name=name,cap=1800,result=rr,model=c,skeleton=pin(R/'SKELETON1221.json')))
  rows.append(rr);dump('LEGACY1221',dict(rows=rows));print('LEGACY',name,rr['Eye'],flush=True);checkpoint('stage5 '+name+' Eye legality '+str(o['status']))
 return rows
if __name__=='__main__':main()
