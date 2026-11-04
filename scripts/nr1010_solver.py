"""Independent solver I/O, physical replay and finite puzzle controls."""
from itertools import permutations, product
import argparse
import json
import random
import subprocess
from nr1010_common import *
from nr1010_tree import alphabet,relationships,TREE

BIN=GEN/'nr1010_consumer'

def chart(N,A,k):
    C=[3*a if A==27 else N*a//A for a in range(A)]
    H={C[a]:2*((a+k)%A) for a in range(A)}
    for c,p in zip(sorted(set(range(N))-set(H)),sorted(set(range(N))-set(H.values()))):H[c]=p
    return [H[p] for p in range(N)]

def physical_pulls(N,A,x,k):
    # Rank movement formulas, independently expressed without rotation tables.
    R=list(range(0,2*A,2));Q=[p for p in range(N) if p not in R]
    ranks={p:(R if p in R else Q).index(p) for p in range(N)}
    out=[]
    for a in range(A):
        b=(a+k)%A;row=[]
        for site in range(N):
            p=(site+1)%N
            if b:
                bank=R if p in R else Q
                p=bank[(ranks[p]+(b if p in R else 3*b)+x)%len(bank)]
            row.append(p)
        out.append(row)
    return out

def encrypt(text,word,q,A,N=83):
    x,k=word;H=chart(N,A,k);pulls=physical_pulls(N,A,x,k)
    # Track the physical position of each named card; pulls move cards by P^-1.
    inverse=[]
    for pull in pulls:
        inv=[0]*N
        for site,old in enumerate(pull):inv[old]=site
        inverse.append(inv)
    ciphertext=[]
    for body in text:
        positions=[H[c] for c in q];encoded=[]
        for a in body:
            wanted=2*((a+k)%A);label=positions.index(wanted);encoded.append(label)
            positions=[inverse[a][p] for p in positions]
        ciphertext.append(encoded)
    return ciphertext

def decode(C,word,q,A,N=83):
    if len(q)!=N or sorted(q)!=list(range(N)):return None
    x,k=word;H=chart(N,A,k);pulls=physical_pulls(N,A,x,k)
    deck=[0]*N
    for label,c in enumerate(q):deck[H[c]]=label
    out=[]
    for body in C:
        d=deck.copy();plain=[]
        for label in body:
            letters=[a for a in range(A) if d[2*((a+k)%A)]==label]
            if len(letters)!=1:return None
            a=letters[0];plain.append(a);d=[d[p] for p in pulls[a]]
        out.append(plain)
    return out

def verify(C,crib,w,A,N=83):
    q=w['q'];p=w['text'];word=w['word']
    return (sorted(q)==list(range(N)) and all(t[:len(c)]==c for t,c in zip(p,crib))
       and decode(C,word,q,A,N)==p and encrypt(p,word,q,A,N)==C)

def encode_input(C,crib,A,N=83,words=None,cap=60,maxw=1000,completions=0):
    words=words if words is not None else list(product(range(A),repeat=2))
    values=[N,A,len(C),len(words),cap,maxw,completions]
    for x,k in words:values.extend([x,k])
    for c,p in zip(C,crib):values.extend([len(c),len(p),*c,*p])
    return ' '.join(map(str,values))+'\n'

class Solver:
    def __init__(self):
        self.process=subprocess.Popen([str(BIN)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1,env=os.environ.copy())
    def solve(self,C,crib,A,**kw):
        self.process.stdin.write(encode_input(C,crib,A,**kw));self.process.stdin.flush()
        line=self.process.stdout.readline()
        if not line:raise RuntimeError(f'solver exited {self.process.poll()}')
        r=json.loads(line)
        assert all(verify(C,crib,w,A,kw.get('N',83)) for w in r['witnesses'])
        return r
    def close(self):
        self.process.stdin.close();self.process.wait(timeout=10)
    def __enter__(self):return self
    def __exit__(self,*args):self.close()

def compile_binary():
    clock('STAGE2_BUILD_BEGIN')
    subprocess.run(['clang++','-std=c++17','-O3',str(ROOT/'scripts/nr1010_consumer.cpp'),'-o',str(BIN)],check=True,env=os.environ.copy())
    write(OUT/'BUILD1010.json',{'source_sha256':sha(ROOT/'scripts/nr1010_consumer.cpp'),'binary_sha256':sha(BIN),'command':'clang++ -std=c++17 -O3 scripts/nr1010_consumer.cpp -o results/natural_redteam_1010_20261104/generated/nr1010_consumer'})

def nominal(w):return (tuple(w['word']),tuple(w['q']),tuple(tuple(p) for p in w['text']))

def brute(C,crib,A,N,words):
    out=set()
    for word in words:
        H=chart(N,A,word[1]);pulls=physical_pulls(N,A,*word)
        for q in permutations(range(N)):
            deck=[0]*N
            for label,site in enumerate(q):deck[H[site]]=label
            plaintext=[];ok=True
            for c,p in zip(C,crib):
                d=deck.copy();plain=[]
                for i,label in enumerate(c):
                    try:a=next(a for a in range(A) if d[2*((a+word[1])%A)]==label)
                    except StopIteration:ok=False;break
                    if i<len(p) and a!=p[i]:ok=False;break
                    plain.append(a);d=[d[v] for v in pulls[a]]
                if not ok:break
                plaintext.append(tuple(plain))
            if ok:out.add((tuple(word),q,tuple(plaintext)))
    return out

def fullplant(seed,A):
    rng=random.Random(seed);lengths=[98,102,117,101,136,123,118,119,113]
    text=[[rng.randrange(A) for _ in range(n)] for n in lengths]
    # Exact reset tree, generated as shared edges with fresh distinct forks.
    def plant(node,prefix):
        if isinstance(node,int):text[node][:len(prefix)]=prefix;return
        d,children=node;common=prefix+[rng.randrange(A) for _ in range(d-len(prefix))]
        branch=rng.sample(range(A),len(children))
        for ch,c in zip(children,branch):plant(ch,common+[c])
    plant(TREE,[])
    q=list(range(83));rng.shuffle(q);word=[rng.randrange(A),rng.randrange(A)]
    C=encrypt(text,word,q,A);crib=[p[:n] for p,n in zip(text,SHAPE)]
    return C,crib,{'text':text,'q':q,'word':word}

def controls():
    clock('STAGE2_CONTROLS_BEGIN');rng=random.Random(1010020000);rows=[]
    with Solver() as solver:
        for i in range(12):
            N,A=7,2;words=list(product(range(A),repeat=2))
            q=list(range(N));rng.shuffle(q);word=rng.choice(words)
            text=[[rng.randrange(A) for _ in range(7)] for _ in range(2)]
            C=encrypt(text,word,q,A,N);crib=[p[:(2+i%3)] for p in text]
            if i%4==3:crib[1][0]^=1
            expected=brute(C,crib,A,N,words)
            r=solver.solve(C,crib,A,N=N,words=words,cap=30,maxw=100000,completions=1)
            actual={nominal(w) for w in r['witnesses']}
            assert r['status'] in ('EMPTY','EXHAUSTIVE')
            assert actual==expected,(i,len(actual),len(expected))
            rows.append({'case':i,'nominal_keys_texts':len(actual),'exact_complete_set':True})
        plants=[];sealed=[]
        for i,A in enumerate([27,30,27,30]):
            C,crib,answer=fullplant(1010021000+i,A)
            write(GEN/f'control_plant_{i}.json',{'C':C,'crib':crib,'A':A})
            write(GEN/f'control_answer_{i}.json',answer)
            r=solver.solve(C,crib,A,cap=60)
            write(GEN/f'control_output_{i}.json',r);sealed.append(sha(GEN/f'control_output_{i}.json'))
            plants.append((C,crib,A,answer,r))
        write(OUT/'CONTROL_OUTPUT_SEAL1010.json',{'before_grade':True,'sha256':sealed})
        full=[]
        for i,(C,crib,A,answer,r) in enumerate(plants):
            assert r['witnesses'],(i,r['status'])
            selected=min(r['witnesses'],key=lambda w:(w['word'],w['q']))
            assert selected['text']==answer['text'],i
            full.append({'case':i,'A':A,'status':r['status'],'witnesses':len(r['witnesses']),'exact':1027,'reencrypted':True})
        C,crib,A,ans,r=plants[0];w=r['witnesses'][0]
        collision=json.loads(json.dumps(w));collision['q'][0]=collision['q'][1]
        wrongsuffix=json.loads(json.dumps(w));wrongsuffix['text'][0][-1]=(wrongsuffix['text'][0][-1]+1)%A
        # An emit-after-update fault changes the first emission of a valid plant.
        p=ans['text'][0];P=physical_pulls(83,A,*ans['word']);H=chart(83,A,ans['word'][1]);D=[0]*83
        for label,c in enumerate(ans['q']):D[H[c]]=label
        shifted=[D[v] for v in P[p[0]]];badfirst=shifted[2*((p[0]+ans['word'][1])%A)]
        faults={'nonbijective_naming':not verify(C,crib,collision,A),
            'wrong_suffix':not verify(C,crib,wrongsuffix,A),
            'emit_after_update':badfirst!=C[0][0]}
        assert all(faults.values())
    write(OUT/'CONTROLS1010_CONSUMER.json',{'reduced_cases':rows,'fullplants':full,'faults':faults,'repairs':[],'pass':True})
    clock('STAGE2_CONTROLS_PASS',reduced=12,fullplants=4,faults=3)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--build',action='store_true');args=ap.parse_args()
    compile_binary() if args.build else controls()
