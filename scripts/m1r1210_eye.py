"""Fixed-design legality re-proof only, after the required pushed freeze."""
from m1r1210_pilot import *
def main():
 clock('stage4_freeze_before_Eye');pilot=read(R/'PILOT1210.json');cfg=config()
 if not pilot['Eye_reproof_admitted']:
  dump('FREEZE1210',dict(status='NOT_ADMITTED',reason='Stage3 completed no plant or null',Eye_bytes_opened=0,engine=pin(ENGINE),source=pin(ROOT/'scripts/m1r1210_x.cpp')));dump('EYE1210',dict(status='NOT_RUN',verdict='SPEED_GAP',reason='Stage3 completed no plant or null; actual packet stays closed',Eye_bytes_opened=0));checkpoint('stage4 not admitted; no Eye access');return
 freeze=dict(utc=utc(),status='FROZEN',engine=pin(ENGINE),source=pin(ROOT/'scripts/m1r1210_x.cpp'),model=cfg,framing=dict(order=['E1','W1','E2','W2','E3','W3','E4','W4','E5'],lengths=L,c0_dropped=True,BOS='tau0',pre49='t',post49='t-ALIGN[b]+offset[b]',ALIGN=ALIGN,tau_carries_across49=True),R='Ciphertext only; no language, crib or source geometry enters search',cap_each=3600,order=['Eye','null0','null1'],tail=dict(order=['RTL_Eye','null2','null3','repeated_sealed1199_plants'],RTL_cap=3600,parent_cap=3600,plant_cap=1800),pilot=pin(R/'PILOT1210.json'),task='Independent legality calls of already-gated fixed M1-3; no design fitting',Eye_bytes_opened=0)
 freeze['drivers']=[pin(ROOT/f'scripts/m1r1210_{s}.py')for s in ['xrun','verify','pilot','eye','tail']]
 dump('FREEZE1210',freeze);checkpoint('FREEZE1210 publish independent M1-3 legality engine before Eye bytes')
 fp=R/'FREEZE1210.json';published=subprocess.check_output(['git','show','origin/main:'+str(fp.relative_to(ROOT))]);assert hashlib.sha256(published).hexdigest()==pin(fp)['sha256']
 e=read(ROOT/'results/rgate_1199_20261108/EYE_ACCESS1199.json')['packet'];packet=sealed(e);ct=packet.get('ciphertext',packet.get('ct'));assert list(map(len,ct))==L
 write(G/'inputs/Eye1210_cached.json',dict(ct=ct));dump('EYE_ACCESS1210',dict(utc=utc(),packet=e,source=str(DONOR/e['path']),freeze=pin(fp),freeze_pushed_before_access=True,engine=pin(ENGINE)))
 rows=[]
 for label in ['Eye','null0','null1']:
  if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<3600+1500+10:
   rows.append(dict(label=label,status='NOT_RUN_TIME',verdict='SPEED_GAP',reason='Full3600s cap cannot fit before25-minute closeout reserve'));continue
  packet=sealed(read(ROOT/f'results/rgate_1199_20261108/SEAL_eye_{label}.json')['input'])if label!='Eye'else dict(ct=ct)
  cc=packet.get('ct',packet.get('ciphertext'))
  o=call(cfg,cc,3600,'reproof_'+label);row=dict(label=label,status=o['status'],seconds=o['seconds'],verdict='AGREES'if o['status']=='UNSAT'else'DISAGREES'if o['status']=='SAT'else'SPEED_GAP',output=o['output_pin'],readable=False,outer_entered=o.get('outer_entered'),filtered=o.get('filtered'),nodes=o.get('nodes'))
  if o['status']=='SAT':
   q,selection=select(o,cfg,cc);verify(q,cfg,cc)
   from m1r1210_bp_readability import score as readable_score
   sc=readable_score(q['plaintext']);row.update(plaintext=[''.join(ABC[a]for a in rr)for rr in q['plaintext']],all_nine_reencrypted=True,selection=selection,readability=sc,readable=sc['accepted_v3'])
   if row['readable']:
    note=ROOT/'notes/M1RED_20261108.md';note.write_text('# M1RED — READABLE LEGAL EYE TEXT\n\nRule: M1-3, frozen X; returned key independently re-encrypts all nine bodies. A27v3 frozen rule passed.\n\n```text\n'+'\n'.join(row['plaintext'])+'\n```\n')
    rows.append(row);dump('EYE1210',dict(status='READABLE_STOP',rows=rows,rule=freeze));checkpoint('readable legal Eye text STOP');return
  rows.append(row);dump('EYE1210',dict(status='RUNNING',rows=rows));print(label,row['verdict'],row['seconds'],flush=True)
 dump('EYE1210',dict(utc=utc(),status='COMPLETE',verdict=rows[0]['verdict'],rows=rows,scope='Fixed M1-3 menu/framing only; cap is UNKNOWN, not independent agreement',Eye_bytes_opened=1));clock('stage4_complete');checkpoint('stage4 independent Eye and two-parent legality verdicts')
if __name__=='__main__':main()
