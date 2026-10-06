from fractions import Fraction as Q
from pathlib import Path
import importlib.util,hashlib,json
ROOT=Path(__file__).resolve().parents[3]
def load(p,name,sha):
 b=p.read_bytes(); assert hashlib.sha256(b).hexdigest()==sha
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 gm=load(ROOT/'scripts/hold_length_group_bound.py','g','3e8fc4e0eb6ada9699f8dfbea0670f39257cde3a948acb77fc4f47f903684b29')
 core=load(ROOT/'scripts/hold_priced_bound.py','c','adcb3ca1b64c647a8c238a9e6d28772f052706b1566a019bd4669289c07a7f74')
 tm=load(ROOT/'results/hold_cross_length_prices_design_v1/tangent_v1/attempt_04/tangent_control.py','t','e8cc241d9d6e26b614c1580ca339f31b7590a9080653531b5aa5c2e346becc7b')
 times={0:{5,7,8},1:{3,4},2:{5,10},3:{0,2,6},4:{9}}
 prep=core.prepare(times,2,gm); prices=(Q(-1,2),Q(-1,2),Q(0))
 ind,groups,meta=gm.tables(times,2); heavy,light=meta['designated'],meta['rest'];labels=heavy+light;n=len(labels);k=len(heavy);u=len(light)
 mismatch=[]; checked=0
 for L in range(1,n+1):
  residues=[{t%L for t in times[x]} for x in labels]; sizes=[len(s) for s in residues];ov=[[0]*n for _ in range(n)]
  for i in range(n):
   for j in range(i+1,n):
    if L>1: ov[i][j]=ov[j][i]=max(len(residues[i]&{(v+d)%L for v in residues[j]}) for d in range(1,L))
  pairlight=sorted((ov[i][j] for i in range(k,n) for j in range(i+1,n)),reverse=True)
  recmap={(r,mask):(m,of,ih,M,imin,imax) for r,mask,m,of,ih,M,imin,imax in prep['records'][L]}
  for mask in range(1<<k):
   H=[i for i in range(k) if mask>>i&1];ih=sum(sizes[i] for i in H);hh=sum(ov[i][j] for a,i in enumerate(H) for j in H[a+1:]);cross=[sum(ov[i][k+j] for i in H) for j in range(u)];cs=sorted(cross,reverse=True)
   for r in range(1,n//L+1):
    m=r*L-len(H);old=groups[L][r][mask]
    if not 0<=m<=u or old is None: continue
    K=(m//L)*(L*(L-1)//2)+(m%L)*(m%L-1)//2
    M=hh+sum(cs[:m])+sum(pairlight[:K]); ls=sorted(sizes[k:]);imin=ih+sum(ls[:m]);imax=ih+(sum(ls[u-m:]) if m else 0)
    got=recmap.get((r,mask)); want=(m,old,ih,M,imin,imax)
    checked+=1
    if got!=want: mismatch.append({'L':L,'r':r,'mask':mask,'got':got,'want':want})
 out={'checked':checked,'metric_mismatches':mismatch[:5], 'core':str(core.evaluate_prepared(prep,prices)[1]),'reference':str(tm.priced_bound(times,2,prices,gm)[1])}
 Path(__file__).with_name('result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
