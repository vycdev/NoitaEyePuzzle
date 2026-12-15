"""Follow-up 5b. Use once interrupt.py screen has completed."""
from interrupt import *

def execute():
    t = time.monotonic()
    ref = json.loads((OUT/'interrupt.json').read_text())['data']['6']
    levels = {}
    budget = [0.,0.]
    with subprocess.Popen([str(GEN/'interrupt'),'interval'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,
                          preexec_fn=worker) as proc:
        st = controls(proc)
        print(st,flush=True)
        for k in (6,8,10,12,14,16):
            data = levels[k]={}
            before = list(budget)
            complete = True
            for name,group in it.groupby(cases(),lambda v:v[0]):
                result = data[name]={}
                for _,cell,B,msgs,rows in group:
                    si,f,r,d = cell
                    assert rows
                    if max(budget)>235:
                        complete = False
                        break
                    rec = run(proc,rows,max(map(len,rows)),k,(9,82,83)[si],d,seconds=4)
                    for j in (0,1):budget[j]+=rec['cpu'][j]
                    result[label(cell)] = rec
                    if k==6:
                        expected = ref[name][label(cell)]
                        for field in ('total','pass1','pass2','middle','cap'):
                            assert expected[field]==rec[field]
                    if rec['cap'] or rec['pass1']:
                        complete = False
                        break
                print(k,name,complete,budget,sum(v['pass1'] for v in result.values()),flush=True)
                save('interval',dict(budget=budget,data=levels))
                if not complete:break
            if not complete or any(v+5*(v-u)>235 for u,v in zip(before,budget)):break
        proc.stdin.close()
        assert proc.wait()==0
    save('interval',dict(budget=budget,data=levels,wall=time.monotonic()-t,cpu=time.process_time(),
                          controls=st,child=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime))
if __name__=='__main__':execute()
