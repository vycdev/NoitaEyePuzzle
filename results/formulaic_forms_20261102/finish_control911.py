"""Finish preserved Newton control after bounded standalone-null repair."""
from run911 import *
def main():
 clock('CONTROL_RESUME_BEFORE');t=time.monotonic();folder=G/'control';packets=[json.loads(x)for x in(folder/'packets.jsonl').open()];assert len(packets)==2048
 rs=[p['row']for p in packets if not p['row']['is_null']];ns=[p['row']for p in packets if p['row']['is_null']];fixture=packets[0];trans=[dict(set_id=p['row']['set_id'],plaintext_MAPW=p['row']['MAPW'],encrypted_MAPW=p['encrypted_map']['MAPW'],encrypted_map=p['encrypted_map'])for p in packets if not p['row']['is_null']]
 k=sum(r['joint']for r in rs);nk=sum(r['joint']for r in ns);pk=sum(x['plaintext_MAPW']for x in trans);ek=sum(x['encrypted_MAPW']for x in trans);p903=prop(k,1024,212,8192);p907=prop(k,1024,47,2048);ptp=prop(pk,1024,ek,1024);errors=[]
 if min(p903,p907)<.01:errors.append('POSITIVE_JOINT_DISAGREES')
 if nk/1024>1/8192:errors.append('POSITIVE_NULL_EXCEEDS_RATE')
 if ptp<.01:errors.append('PLAINTEXT_SCREEN_DISAGREES_ENCRYPTED_MAP')
 # The old Newton-only null packing attempt never produced a card. A longer
 # pinned public document repairs that construction without observer tuning.
 d=null_doc(next(d for d in documents()if d['id']=='pg8106'));text=d['text'];starts=d['starts'];formula='THE WORD WAS WRITTEN IN THE BOOK OF WISDOM ';rows=[]
 for b,n in enumerate(L):
  at=25+b*3;start=starts[b*101];row=text[start:start+n]
  if b<7:row=row[:at]+formula+row[at+len(formula):]
  rows.append(row)
 alph=ALPH['en'];s=dict(text=rows,pt=[[alph.index(c)for c in r]for r in rows],genre='control',language='en',book='pg8106',start=0)
 q,nr=make_null(s,d,'911|shifted_formula_repair1|null');sc=source_fields(s['pt']);qc=source_fields(q)
 if sc['text_M']<12:errors.append('SHIFTED_FORMULA_M_FAIL')
 if qc['text_M']>=12:errors.append('SHIFTED_FORMULA_NULL_M_PASS')
 qe=null_errors(s,[''.join(alph[x]for x in row)for row in q],nr)
 if qe:errors.extend(qe)
 (folder/'formula.json').write_text(canonical(dict(source=s,null_pt=q,null_receipt=nr,source_fields=sc,null_fields=qc))+'\n')
 faults={}
 a=copy.deepcopy(fixture);a['row']['bins']=[sum(a['row']['lag'][lo-1:hi])for lo,hi in [(1,5),(6,9),(10,17),(18,33),(34,64)]];e=integrity(a);faults['lag_bin_off_by_one']=dict(errors=e,label=final_label(errors=e))
 a=copy.deepcopy(fixture);a.update(natural=s,null_pt=s['pt'],null_receipt=nr);e=integrity(a);faults['null_keeps_12run']=dict(errors=e,label=final_label(errors=e))
 a=copy.deepcopy(fixture);a['expected_record_ids']=list(range(9));a['record_ids']=[1,0,*range(2,9)];a['pt'][0],a['pt'][1]=a['pt'][1],a['pt'][0];e=integrity(a);faults['wrong_body_order']=dict(errors=e,label=final_label(errors=e))
 if any(x['label']!='FAILED_CONTROL'for x in faults.values()):errors.append('FAULT_NOT_CAUGHT')
 (folder/'transport.jsonl').write_text(''.join(canonical(x)+'\n'for x in trans))
 result=dict(status='PASS'if not errors else'FAILED_CONTROL',errors=errors,positive=dict(n=1024,joint=k,rate=k/1024,reference903=[212,8192],p903=p903,reference907=[47,2048],p907=p907,null_joint=nk,null_rate=nk/1024),plaintext_transport=dict(n=1024,plaintext_MAPW=pk,encrypted_isomorph_MAPW=ek,two_sided_p=ptp,discordances=sum(x['plaintext_MAPW']!=x['encrypted_MAPW']for x in trans),note='907 row907 attaches source MAPW to ciphertext rows. This control additionally uses frozen ciphertext discover/core751 and the same merged-map clauses. The two shares are not interchangeable.'),formula=dict(M=sc['text_M'],null_M=qc['text_M'],null_receipt=nr),faults=faults,seconds=charge('control_finish',t))
 save('CONTROLS.json',result);clock('STAGE2_CHECKPOINT',status=result['status']);print(canonical(result))
if __name__=='__main__':main()
