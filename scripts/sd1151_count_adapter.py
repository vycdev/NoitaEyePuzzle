"""Literal pinned COUNTGATE1141 adapter and64paired framed horizon controls."""
from sd1151_countgate import *
from sd1151_consumer import consumer
from sd1151_reference import reference

def frame(raw):
 out=[];off=0
 for n in L:out.append(raw[off:off+n]);off+=n
 return out

def main():
 clock('count_adapter_before');ns=dict(globals());defs(P/'scripts/m96_1141_countgate.py',{'summary','expectation','admission_report'},ns);rows=[]
 for row in read(R/'SOURCESAT1151.json')['rows']:
  if row['G_NAT']['verdict']!='WITNESS':continue
  name=row['id'];cg=countgate(name)
  if cg['status']!='ADMIT':continue
  naming=math.factorial(83) if name in ('T_LINEAR','T_POLY') else 1;mechanical=82*83**2 if name=='T_POLY' else 1 if name=='T_LINEAR' else 83**83 if name=='CA_LINEAR' else 83**49;N=naming*mechanical;cache={};audit=[]
  def death(raw):
   key=tuple(raw)
   if key not in cache:
    ct=frame(raw);o=consumer(name,ct,2)
    if o['status']=='SAT':assert reference(name,o['key'],o['plaintext'])==ct
    dd=o.get('first_death',{});status='EXACT_DEATH' if dd.get('status')=='EXACT_DEATH' else 'SURVIVES_1027' if o['status']=='SAT' else 'WALL';cache[key]=dd.get('death') if status=='EXACT_DEATH' else None;audit.append(dict(status=status,full_status=o['status'],first_death=dd))
   return cache[key]
  r=ns['admission_report'](label=name,mechanical_count=mechanical,naming_count=naming,alias_classes=N,reach=[27],first_death=death,proof=cg['proof'],samples=64,seed_base=1151180000+100*read(R/'SOURCESAT_SPEC1151.json')['scope_order'].index(name),horizon=1027)
  r.update(framing=L,paired_callback_audit=audit,framing_qualification='Each1027uniform string is split into the exact933nine-body lengths. Empty fixed numeric cells make the two callback arms identical, intentionally paired rather than independent. The later Eye study has a separately frozen opening-conditioned generator.',source_count_proof=cg)
  if name=='T_POLY':r['alias_qualification']='The literal adapter is evaluated with the nominal finite menu and a conservative alias-class upper bound. Admission is credited only through the separate proved interval: E49loweruses the83!linear subfamily and Eclasses1027upperuses the full nominal menu. No unsupported exact coefficient/naming quotient is claimed.'
  assert r['admitted'] and cg['status']=='ADMIT';rows.append(r);print('COUNT_ADAPTER',name,r['random_unconditioned']['mean'],flush=True)
 write(R/'COUNT_ADAPTER1151.json',dict(status='PASS',reports=rows,definition_pin=pin(P/'scripts/m96_1141_countgate.py'),functions_unchanged=['summary','expectation','admission_report'],no_gate_credit=True));clock('count_adapter_complete')
if __name__=='__main__':main()
