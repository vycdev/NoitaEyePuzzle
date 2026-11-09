"""Prospective copy-use audit and zero-added-bit host variants."""
from sh1223_models import *
def spans():
 s=read(G/'pins/SKELETON1221.json');out=[]
 for g,body,starts in [('0',list(range(3)),[54,57,60]),('3',list(range(3,9)),[50,52,54,56,58,60])]:
  for lo,hi in s['spans'][g]:
   for i,j in itertools.combinations(range(len(body)),2):out.append((body[i],starts[i]+lo,body[j],starts[j]+lo,hi-lo))
 return out
def variant_designs():
 ds=[]
 for d in designs():
  if d['index'] not in [2,6,10,12,13,15]:continue
  for v in ['V_S2C','V_FREE']:
   x=dict(d);x.update(name=d['name']+'__'+v,base_host=d['name'],variant=v,added_bits=0,reset='BOS,28,36'+('; S2c entrances [86,89,92,50,52,54,56,58,60]' if v=='V_S2C' else '; no copy entrance reset'),source_skeleton='S2c Git d5a68d1cc; 135 ties');ds.append(x)
 return ds
def freeze():
 clock('stage1_start');assert read(R/'STAGE0_1223.json')['status']=='PASS'
 locations=[]
 for file in ['models','stage1','stage2','sources','root','solver','replay.cpp','stage3','null']:
  path='scripts/m108_1216_'+(file if '.' in file else file+'.py');raw=object_bytes('cddc76945',path).decode();hits=[]
  for n,line in enumerate(raw.splitlines(),1):
   if any(w in line for w in ['ALIGN','boundaries','local(','before(','COPIES','isomorph','copied','core','54,57','50,52','source_geometry','local atlas','channels','keyroot','load_packets']):hits.append(dict(line=n,text=line))
  locations.append(dict(path=path,commit='cddc76945',sha256=hashlib.sha256(raw.encode()).hexdigest(),locations=hits))
 dump('COPYUSE1223',dict(utc=utc(),code=locations,summary=dict(encoder='Resets finite source state and local atlas clock at old ALIGN per body.',admission='Source imposes34-character copies; thirteenth feature counts18 old isomorph windows; physical witness also requires all18.',root='No copy equality constraints, but occupied images/reachable states depend on local clock reset at ALIGN.',R='No explicit source-copy equality constraints or18-window tests. R still resets state and atlas at ALIGN; repeated(glyph,local-clock) channels share letter/context and force copied alignments when local clocks agree.',cpp='Same old ALIGN resets independently implemented.',null='Locks all detected rich isomorph spans and borders; does not use old18window table directly.'),SAME_AS_1216=[],qualification='Every admitted host R consumes old entrance resets; none qualifies SAME_AS_1216. UNSAT is scoped to those reset laws, not to continuous-state variants.'))
 ds=variant_designs();bits=4+math.lgamma(84)/math.log(2);loss=math.log2(83/27)
 dump('VARIANT_PROTOCOL1223',dict(utc=utc(),hosts=ds,spans=spans(),counting=dict(nominal_bits=bits,expected_log2_255=bits-255*loss,expected_log2_1027=bits-1027*loss,pass_counting=bits-255*loss>=0),screen=dict(n=200,source='Fresh iid A27 subject to S2c ties and opening/mask inequalities, same source packet for each host, new orientation/naming for each.',seed=1223100000,rule='Each of200packets must make every retained pair-span isomorphic, and at least one retained pair-span nonliteral in each packet. This is the weakest packet-level nonliteral interpretation; single-cell spans may be literal.',not_identical='All-literal packets fail even if isomorphic. Failed plants remain failures; no replacement or selected-key filtering.'),stage2=dict(n_each_language=200,features='1216 first12profile columns unchanged; replace old18whole-window count by retained S2c pair-span isomorph count (18, though only9independent new ties).',target=[50,3,8,12,16,9,2,28,22,4,29,17,18],admission='Both languages target in empirical2.5–97.5bands, >=10/200 joint+mask; unary existential F; complete physical witness all83/no-double/opening/mask/S2c copies/chi83<=180.',root='All16orientations; Eye plus8fresh S2c parents plus200fresh known-key/unknown-key plants per variant; no language or plaintext fit.',retention='At most3 admitted: EyeSURVIVES first, then V_FREE before V_S2C, then1216proposal order.',Eye_access='Only named Stage2 root calls, eight-parent generator, clean-room replay of legacy frozen Tropical Eye call after this and CROSSCHECK freeze pushed.',contrast='Eye survives and >=6/8parents reject OR Eye rejects and >=6/8parents survive.'),remaining='Controls, pilots and 4+4gates require separate pushes before inputs; reserve3600sEye and1500scloseout before any gate. Caps never shortened.'))
 checkpoint('stage1 prospective variant counting copy screen and stage2 protocol freeze')
def screen():
 from sh1223_geometry import iid_packet
 clock('stage1_screen');p=read(R/'VARIANT_PROTOCOL1223.json');rows=[]
 for d in p['hosts']:
  clock('variant:'+d['name']);bulk=[]
  for j in range(200):
   pt=iid_packet(1223100000+j);k,s=draw(1223110000+j+d['index']*1000,d);ct=encode(d,k,s,pt)
   comparisons=[]
   for a,u,b,v,n in spans():
    x,y=ct[a][u:u+n],ct[b][v:v+n];comparisons.append(dict(span=[a,u,b,v,n],isomorphic=pattern(x)==pattern(y),literal=x==y))
   bulk.append(dict(case=j,isomorphic=all(x['isomorphic'] for x in comparisons),nonliteral=any(not x['literal'] for x in comparisons),comparisons=comparisons))
  path=G/f'outputs/copy_screen_{d["name"]}.json';write(path,bulk);ok=all(x['isomorphic'] and x['nonliteral'] for x in bulk)
  rows.append(dict(name=d['name'],base_host=d['base_host'],variant=d['variant'],added_bits=0,counting=p['counting'],n=200,isomorphic_packets=sum(x['isomorphic'] for x in bulk),nonliteral_packets=sum(x['nonliteral'] for x in bulk),joint_packets=sum(x['isomorphic'] and x['nonliteral'] for x in bulk),pass_screen=ok,status='RETAIN_FOR_ADMISSION' if ok else 'DROPPED_COPY_SCREEN',reason=None if ok else 'At least one fresh packet violates required S2c isomorphism or every retained copy is literal',bulk=pin(path)))
  print('VARIANT',rows[-1]['name'],rows[-1]['joint_packets'],'/200',flush=True)
 dump('VARIANTS1223',dict(utc=utc(),rows=rows,retained=[r['name'] for r in rows if r['pass_screen']],all_R_variants_changed=True,SAME_AS_1216=[],frozen_protocol=pin(R/'VARIANT_PROTOCOL1223.json')))
 clock('stage1_complete');checkpoint('stage1 VARIANTS1223 fresh copy-screen verdicts')
if __name__=='__main__':freeze() if sys.argv[1]=='freeze' else screen()
