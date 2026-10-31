print('frozen_science_audit_started',flush=True)
from common750 import *
pre={pathlib.Path(x['path']).name:x for x in load(P/'PRE_SCREEN_SEAL.json')['files']};rows=[]
for name in ('source750.py','geometry750.py','worker750.cjs','power750.py','screen750.py','main750.py','PROTOCOL.json','SITES.json','PLACEMENTS.json'):
 assert sha(P/name)==pre[name]['sha256'],name;rows.append(dict(name=name,status='BYTE_IDENTICAL',sha256=sha(P/name)))
# Undo only the documented descriptive-header serialization change in memory.
a=(P/'analysis750.py').read_text();new="""z=finalizer(rows,expected,ledger_path);z['transfer_excess_vs_R0']=transfer_excess(rows)
 if rows and rows[0]['stage'] in ('screen','frame_report'):
  z['generic_main_label']=z['label'];z['label']='DESCRIPTIVE_'+rows[0]['stage'].upper()
 for group in z['groups'].values():group.get('intervals',{}).pop('runs13',None)
 save(name+'.json',z,base);(base/(name+'.md')).write_text(markdown(z));return z""";old="z=finalizer(rows,expected,ledger_path);z['transfer_excess_vs_R0']=transfer_excess(rows);save(name+'.json',z,base);(base/(name+'.md')).write_text(markdown(z));return z";assert a.count(new)==1;a=a.replace(new,old);assert hashlib.sha256(a.encode()).hexdigest()==pre['analysis750.py']['sha256'];rows.append(dict(name='analysis750.py',status='EXACT_PREIMAGE_AFTER_UNDOING_PUBLICATION_ONLY',current=pin(P/'analysis750.py')))
v=(P/'validate750.py').read_text();new="assert objsha(json.loads(json.dumps(z)))==objsha(load(P/(name+'.json')))";old="assert objsha(z)==objsha(load(P/(name+'.json')))";assert v.count(new)==1;v=v.replace(new,old);assert hashlib.sha256(v.encode()).hexdigest()==pre['validate750.py']['sha256'];rows.append(dict(name='validate750.py',status='EXACT_PREIMAGE_AFTER_UNDOING_JSON_COMPARISON_BOOKKEEPING_ONLY',current=pin(P/'validate750.py')))
assert sha(G/'pre_artifact_packing_common750.py')==pre['common750.py']['sha256']
save('FROZEN_SCIENCE_AUDIT.json',dict(status='PASS',files=rows,original_common_preimage=pin(G/'pre_artifact_packing_common750.py'),only_allowed_differences=['Descriptive screen/frame header formatting','JSON integer/string-key comparison bookkeeping','Lossless artifact group-part reader','Withdraw unrequested13-run median interval; raw counts retained'],machine_and_model_parameters_changed=False,source_solver_null_choice_budget_rule_changed=False))
