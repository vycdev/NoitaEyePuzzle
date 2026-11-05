"""Independent native-file accounting and physical witness replay after sealing."""
from tp1057_common import *
def parse(path):
 t=iter(Path(path).read_text().split());n=int(next(t));a=int(next(t));b=int(next(t));cap=float(next(t));limit=int(next(t));unused=int(next(t));arm=int(next(t));seed=int(next(t));profile=int(next(t));dom=[]
 for _ in range(4):dom.append([int(next(t))for _ in range(int(next(t)))])
 q=[int(next(t))for _ in range(n)];ct=[];cr=[]
 for _ in range(b):
  length=int(next(t));known=int(next(t));ct.append([int(next(t))for _ in range(length)]);cr.append([int(next(t))for _ in range(known)])
 extra=list(t);mode=0;pairs=[];opens=[]
 if extra:
  z=iter(extra);mode=int(next(z));pairs=[[int(next(z)),int(next(z))]for _ in range(int(next(z)))];opens=[[int(next(z)),int(next(z))]for _ in range(int(next(z)))];order=[int(next(z))for _ in range(int(next(z)))];assert not list(z)
 return dict(n=n,a=a,ct=ct,cr=cr,q=q,mode=mode,pairs=pairs,opens=opens,cap=cap,arm=arm)
def main():
 clock('independent_native_recount_before');assert(R/'PILOT_OUTPUT_SEAL1057.json').exists(),'Do not inspect pilot outputs before whole packet seal'
 phy={};definitions(ROOT/'scripts/hy1019_physical.py',{'physical_key','encrypt','decode'},phy);rows=[];chars=0;count=0;pilot=0;cap_total=0;native_total=0
 for ip in sorted((G/'inputs').glob('*.in')):
  p=parse(ip);op=G/'outputs'/(ip.stem+'.jsonl');assert op.exists();out=[json.loads(s)for s in op.read_text().splitlines()];ws=[w for w in out if w['type']=='witness'];summary=out[-1]if out else None
  if ip.stem=='control_fault1':assert not out
  else:assert summary['type']=='summary'
  for w in ws:
   pt=decode_legal(w['keyword'],w['q'],p['ct'],p['cr'],p['a'],p['n']);assert pt is not None and encrypt(w['keyword'],w['q'],pt,p['a'],p['n'])==p['ct'];flat=sum(pt,[]);assert all(flat[a]==flat[b]for a,b in p['opens']);assert p['mode']!=1 or all(flat[a]==flat[b]for a,b in p['pairs'])
   if p['n']==83:assert phy['decode']('M61_A4',w['keyword'],w['q'],p['ct'],p['a'])==pt and phy['encrypt']('M61_A4',w['keyword'],w['q'],pt,p['a'])==p['ct']
   chars+=sum(map(len,pt));count+=1
  ispilot=ip.stem.startswith('pilot_');pilot+=ispilot;cap_total+=p['cap'];native_total+=summary['seconds']if summary else 0
  rows.append(dict(name=ip.stem,kind='pilot'if ispilot else'control',input=pin(ip),output=pin(op),witnesses=len(ws),reencrypted_characters=sum(sum(map(len,p['ct']))for _ in ws),status=summary['status']if summary else'EXPECTED_INPUT_REJECTION',cap=p['cap'],native_seconds=summary['seconds']if summary else None))
 streams=read(R/'PILOT_OUTPUT_SEAL1057.json')['streams'];assert sum(len(s['stages'])for s in streams)==pilot
 write(R/'INDEPENDENT_CALL_RECOUNT1057.json',dict(status='PASS',native_calls=len(rows),control_native_calls=len(rows)-pilot,pilot_native_calls=pilot,pilot_portfolios=len(streams),planned_pilot_portfolios=24,witnesses=count,witness_reencrypted_characters=chars,cap_seconds_sum=cap_total,native_seconds_sum=native_total,expected_input_rejections=sum(r['status']=='EXPECTED_INPUT_REJECTION'for r in rows),rows=rows))
 clock('independent_native_recount_checkpoint',native_calls=len(rows),pilot_portfolios=len(streams),witnesses=count,reencrypted_characters=chars)
if __name__=='__main__':main()
