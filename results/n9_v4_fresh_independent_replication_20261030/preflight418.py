"""Run and checkpoint the final pre-freeze controls sequentially."""
import subprocess,sys
from pipeline418 import R,clock,save

def main():
    rows=[]
    for name in ('finite418.py','endpoint418.py','precheck418.py','test_finalizer418.py','fault_controls418.py','rehearsal_replay418.py'):
        before=clock(name+'_before')
        child=subprocess.run([sys.executable,'-B',str(R/name)],capture_output=True,text=True)
        after=clock(name+'_after')
        rows.append({'script':name,'exit_code':child.returncode,'before':before,'after':after,'stdout':child.stdout[-3000:],'stderr':child.stderr[-3000:]})
        save('PREFLIGHT418.json',{'status':'PASS' if all(r['exit_code']==0 for r in rows) and len(rows)==6 else 'INCOMPLETE','rows':rows})
        if child.returncode:raise RuntimeError('preflight failure '+name+': '+child.stderr[-3000:])
    print('final preflight PASS',flush=True)
if __name__=='__main__':main()
