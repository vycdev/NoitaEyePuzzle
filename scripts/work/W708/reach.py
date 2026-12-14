"""Chronological reachability, both arcs and unstructured small supports."""
from time import monotonic
import sys
import subprocess
import run as P
import support


def main():
    opening="opening" in sys.argv
    engine="opening" if opening else "reach"
    report=dict(check=support.tests(engine),runs=[])
    print(report,flush=True)
    t0=monotonic()
    tables,rows=P.decks(),P.wires()
    active=[(name,f) for name in tables for f in (1,3)]
    limit=900 if opening else 1200
    levels=range(6,9) if opening else ([0] if "arcs" in sys.argv else [0,*range(6,13)])
    for k in levels:
        for name,f in active.copy():
            remaining=limit-(monotonic()-t0)
            if remaining<=0: return
            data=P.line([name,f,k])+P.packet(tables[name],[r[f:25 if opening else None] for r in rows])
            try:
                proc=subprocess.run([str(P.WORK/engine),"search"],input=data,text=True,
                                    stdout=subprocess.PIPE,timeout=remaining,check=True)
            except subprocess.TimeoutExpired:
                report["timed_out"]=dict(deck=name,frame=f,k=k,seconds=remaining)
                P.write(engine,report)
                return
            line=proc.stdout.split()
            assert line[:3]==[name,str(f),str(k)]
            r=dict(deck=name,frame=f,k=k,seconds=float(line[3]),probes=int(line[4]))
            if k:
                r["state"]=line[5]
                r.update(zip("closed nodes terminal pruned split verified fallback".split(),
                             map(int,line[6:]),strict=True))
                assert r["verified"]==r["terminal"]+r["pruned"]+r["split"]
                if r["state"]!="zero": active.remove((name,f))
                else: assert r["nodes"]==r["verified"] and r["closed"]==6806
            else:
                r["max_rejected_length"]={i-1:int(x) for i,x in enumerate(line[5:]) if int(x)}
                assert sum(r["max_rejected_length"].values())==6806*83
            print(r,flush=True)
            report["runs"].append(r)
            P.write(engine,report)


if __name__=="__main__": main()
