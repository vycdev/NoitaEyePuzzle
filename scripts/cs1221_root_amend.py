"""Prospective completion of the already required identity-chart precheck."""
from cs1221_admission import *
def freeze():
 clock('stage3_identity_precheck_amendment');old=read(R/'ROOT1221.json');dump('ROOT_V1_1221',old);dump('EYE_CONTRAST_V1_1221',read(R/'EYE_CONTRAST1221.json'));dump('ROOT_AMEND_FREEZE1221',dict(utc=utc(),root=pin(ROOT/'scripts/cs1221_root.py'),code=pin(Path(__file__)),prior=pin(R/'ROOT_V1_1221.json'),reason='V1arcconsistencyplusHallwasasoundrelaxationbutomittedthealreadyimplementedenginecopy_certificateidentityspecialcase. X[g]=X[h]withg!=hisimpossibleunderbijectivenaming, evenifbothdomainscoincideandHallcanmatchseparately. Rootnowcallsthesamehistory-certifiedprecheckbeforedomainrelaxation. Noencoder/source/budget/keep-rulechange. Existingv1resultsarepreservedandarenotfalseexclusions.',controls='200freshS2cplantsperdesignusingnew122141seeds;truthmustremainadmitted;thenoneamendeddisclosedEye/8parentscreen',no_new_Eye_read_before_freeze=True));checkpoint('stage3 push identity precheck completion and preserve first screen')
def main():
 pushed('ROOT_AMEND_FREEZE1221');clock('stage3_amended_roots');from cs1221_audit import load_packets
 packets=[load_packets()[0]]+[(f'parent{j}',read(ROOT/x['packet']['path'])['ct'])for j,x in enumerate(read(R/'PARENTS1221.json')['rows'])];screen=[];ads=read(R/'ADMISSION1221.json')['admitted']
 for d in designs():
  for j in range(200):
   heartbeat('amended_root_controls');lang=('EN','FI')[j%2];book=next(x['book']for x in read(R/'SOURCES1221.json')['books']if x['language']==lang and x['role']=='panel');pt,_=source_packet(lang,1221410000+d['order']*1000+j,book=book);k,s=draw(1221430000+d['order']*1000+j,d);ct=encode(d,k,s,pt);r=root(d,ct);assert r['status']=='SURVIVES'
  rr=[]
  for n,ct in packets:
   r=root(d,ct);p=G/f'outputs/root_v2_{d["name"]}_{n}.json';write(p,r);rr.append(dict(packet=n,status=r['status'],seconds=r['seconds'],first_constraint=next((x.get('constraint')for x in r['rows']if x['status']=='REJECTS'),None),artifact=pin(p)))
  eye=rr[0]['status'];counts=collections.Counter(x['status']for x in rr[1:]);contrast=(eye=='REJECTS'and counts['SURVIVES']>=6)or(eye=='SURVIVES'and counts['REJECTS']>=6);screen.append(dict(name=d['name'],admitted=d['name']in ads,Eye=eye,parent_counts=dict(counts),EYE_CONTRAST1221=contrast,controls=200,extra_bits=0,order=d['order'],packets=rr));dump('ROOT_PROGRESS1221',dict(rows=screen));print('AMENDED_ROOT',d['name'],eye,dict(counts),contrast,flush=True)
 ranked=sorted([x for x in screen if x['admitted']],key=lambda x:({'SURVIVES':0,'REJECTS':2}[x['Eye']],x['extra_bits'],x['order']));dump('ROOT1221',dict(rows=screen,retained=[x['name']for x in ranked[:3]],EYE_CONTRAST1221=any(x['EYE_CONTRAST1221']for x in screen),version=2));dump('EYE_CONTRAST1221',dict(value=any(x['EYE_CONTRAST1221']for x in screen),rows=[{k:x[k]for k in('name','Eye','parent_counts','EYE_CONTRAST1221')}for x in screen],version=2));checkpoint('stage3 corrected precheck controls and final disclosed roots')
if __name__=='__main__':{'freeze':freeze,'run':main}[sys.argv[1]]()
