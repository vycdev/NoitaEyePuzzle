import sys, random, hashlib
sys.dont_write_bytecode=True
from independent898 import *
sys.path.insert(0,str(ROOT.parent/'marathon53_20261102'))
from small896 import expand as reference
from rebuild896 import physical_encrypt

def compare(seed):
    rng=random.Random(seed);rows=[]
    for i in range(64):
        A=27 if i%2==0 else 30;k=key(rng,A)
        p={'law':'B2','A':A,'word':k['w'],'label_multiplier':k['mul'],'label_offset':k['off'],'counter':0,'table':[]}
        old=reference(p);new=expand(**k)
        packet=[[rng.randrange(A) for _ in range(n)] for n in LENGTHS]
        expected=physical_encrypt(packet,old);got=encode(packet,**k)
        rows.append({'i':i,'A':A,'key':k,'readers':old['read']==new[0], 'deck':old['deck']==new[1], 'actions':old['actions']==new[2], 'cipher':expected==got, 'roundtrip':decode(got,**k)==packet,'sha256':hashlib.sha256(bytes(sum(got,[]))).hexdigest()})
    return {'seed':seed,'rows':rows,'pass':all(r['cipher'] and r['actions'] and r['roundtrip'] for r in rows)}

if __name__=='__main__':
    dump(sys.argv[1],compare(int(sys.argv[2])))
