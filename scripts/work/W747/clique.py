from tapes import *
def invoke(spec,b):
    v=subprocess.run([str(GEN/'bound'),str(b),'check'],input=spec,text=True,stdout=subprocess.PIPE,check=True)
    return v.stdout.split()

def main():
    before=time.monotonic()
    out={}
    for k,rows in inputs().items():
        out[k]={}
        for m,b in [(2,16),(3,7),(4,4)]:
            v=invoke(task(82,rows,m),b)
            print(k,m,v,flush=True)
            out[k][m]=v
            save('clique',out)
        if time.monotonic()-before>1500:break
if __name__=='__main__':main()
