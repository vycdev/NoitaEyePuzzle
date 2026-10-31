from common750 import *
p=P/'analysis750.py';s=p.read_text();old="z=finalizer(rows,expected,ledger_path);z['transfer_excess_vs_R0']=transfer_excess(rows);save(name+'.json',z,base);(base/(name+'.md')).write_text(markdown(z));return z"
new="""z=finalizer(rows,expected,ledger_path);z['transfer_excess_vs_R0']=transfer_excess(rows)
 if rows and rows[0]['stage'] in ('screen','frame_report'):
  z['generic_main_label']=z['label'];z['label']='DESCRIPTIVE_'+rows[0]['stage'].upper()
 save(name+'.json',z,base);(base/(name+'.md')).write_text(markdown(z));return z"""
assert old in s;p.write_text(s.replace(old,new))
from analysis750 import markdown,seal_state
path=P/'SCREEN_TABLES.json';z=load(path);before={k:v for k,v in z.items() if k not in ('label','generic_main_label')};finger=objsha(before);original_label=z['label'];z['generic_main_label']=z['label'];z['label']='DESCRIPTIVE_SCREEN';save('SCREEN_TABLES.json',z);(P/'SCREEN_TABLES.md').write_text(markdown(z));assert objsha({k:v for k,v in load(path).items() if k not in ('label','generic_main_label')})==finger
x=load(P/'REPAIRS.json');x['formatting'].append(dict(reason='Generic main finalizer rendered screen-only prefixed arms as INCOMPLETE despite complete Stage2. Descriptive screen/frame table headers now say DESCRIPTIVE_SCREEN/FRAME_REPORT and retain generic_main_label; all nonlabel fields identical.',all_nonlabel_fields_sha256=finger,old_label=original_label,new_label='DESCRIPTIVE_SCREEN'));save('REPAIRS.json',x);seal_state()
save('DESCRIPTIVE_HEADER_REPAIR.json',dict(status='PASS',all_nonlabel_values_identical=True,canonical_nonlabel_hash=finger,main_label_function_unchanged=True,renderer_control_labels_unchanged=True))
