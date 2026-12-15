"""K=12 interval verification with incident-rank bounds."""
from interrupt import *

def execute():
    t = time.monotonic()
    ref = json.loads((OUT/'interval.json').read_text())['data'].get('12',{})
    data = {}
    budget = [0.,0.]
    with subprocess.Popen([str(GEN/'interrupt'),'interval','support'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,
                          preexec_fn=worker) as proc:
        st = controls(proc,True)
        print(st,flush=True)
        for name,group in it.groupby(cases(),lambda v:v[0]):
            result = data[name]={}
            for _,cell,B,msgs,rows in group:
                si,f,r,d = cell
                assert rows and max(budget)<78
                rec = run(proc,rows,max(map(len,rows)),12,(9,82,83)[si],d,seconds=4)
                for j in (0,1):budget[j]+=rec['cpu'][j]
                result[label(cell)] = rec
                old = ref.get(name,{}).get(label(cell))
                if old and not old['cap'] and not rec['cap']:
                    assert old['total']==rec['total'] and old['pass1']>=rec['pass1']
            print(name,budget,sum(v['cap'] for v in result.values()),sum(v['pass1'] for v in result.values()),flush=True)
            save('support',dict(budget=budget,data=data))
        proc.stdin.close()
        assert proc.wait()==0
    save('support',dict(budget=budget,data=data,wall=time.monotonic()-t,cpu=time.process_time(),
                        controls=st,child=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime))
if __name__=='__main__':execute()
