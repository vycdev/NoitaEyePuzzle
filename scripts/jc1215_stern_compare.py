"""Unlock the predeclared comparison using a sealed read-only Eye verdict."""
from jc1215_common import *
def main():
    clock('STERN_receipt_comparison');watch(True);publication();j=job_path();s=read(j/'PROGRESS.json');tag='eye_M1_STERN17';p=R/'EYE_CONTRAST1215_M1_STERN17.json'
    if not p.exists() or tag not in s['completed']:return
    row=s['completed'][tag];op=j/f'calls/{tag}.json';q=pin(op);assert q['sha256']==row['seal']['output']['sha256'];o=read(op);f=read(p)
    controls_ok=len(f['rows'])==4 and all(r['status']=='SAT' and r.get('all_nine_reencrypted') for r in f['rows'])
    f['EYE_CONTRAST1215']='YES' if controls_ok and o['status']=='UNSAT' and o.get('branches')==0 else 'UNRESOLVED'
    f.update(comparison_utc=utc(),pre_Eye_synthetic_precheck=True,Eye_receipt=o,Eye_output=pin(op),Eye_completed_seal=row['seal'],comparison_rule='YES iff all four legal positives pass root and sealed Eye is UNSAT before plaintext branching. Parent root comparison is separately recorded; caps are UNKNOWN.')
    write(p,f);dump('JOB_EYE1215_M1_STERN17_MAIN',dict(utc=utc(),result=o,gate=s['designs']['M1_STERN17']['gate'],completed_call=row,foreground_Eye_ciphertext_bytes_opened=0))
    dump('EYE_CONTRAST1215',dict(utc=utc(),primary_design='M1_BEATTY17',designs={p.stem:dict(verdict=read(p)['EYE_CONTRAST1215'],receipt=pin(p)) for p in sorted(R.glob('EYE_CONTRAST1215_M1_*.json'))},Eye_bytes_opened=0))
    checkpoint('STERN17 sealed Eye receipt and predeclared synthetic comparison')
if __name__=='__main__':main()
