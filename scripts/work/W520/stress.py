import json,time
import screen as s

if __name__=='__main__':
    start=time.monotonic()
    b=s.inputs()
    free,sides,dup=s.design(b)
    results={}
    for arm in ['light','light_random','random']:
        chosen=s.choose(sides) if arm=='random' else {'P04R':8,'P08R':8}
        rows=[]
        for i in (range(24,120) if arm=='random' else range(24)):
            z=s.plant(b,free,sides,chosen,arm,i)
            rows.append(s.test(z,free,sides,f'{arm}|{i}|'))
        results[arm]=rows
        print(arm,sum(r['hit'] for r in rows),time.monotonic()-start,flush=True)
    (s.OUT/'stress.json').write_text(json.dumps(results,indent=1)+'\n')
