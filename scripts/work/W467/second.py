"""Recompute every distinct training result before opening assignments."""
from score import *
def main():
    start=time.monotonic()
    with subprocess.Popen([G/'check'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        @lru_cache(None)
        def learn(train):
            return send(proc,train)
        records=[]
        for i,t in enumerate(json.loads((G/'flat.json').read_bytes())):
            x=learn(tuple(tuple(t[j][24:]) for j in TRAIN))
            records.append(x)
            if i%100==0:print(i,time.monotonic()-start,flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    out=G/'second.json'
    out.write_text(json.dumps(records,separators=(',',':')))
    (R/'second.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,digest=sha(out)))+'\n')
if __name__=='__main__':main()
