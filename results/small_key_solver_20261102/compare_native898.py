"""Closeout replay against896's unchanged native codec, on64 new packets."""
from runtime898 import *
sys.path.insert(0,str(ROOT.parent/'marathon53_20261102'))
from small896 import expand as reference

def run():
    t=time.monotonic();libpath=ROOT.parent/'marathon53_20261102/generated/source878.dylib'
    lib=C.CDLL(str(libpath));lib.codec759.argtypes=[P,C.c_int]+[P]*4+[C.c_int]*4+[P]
    rng=random.Random(89801103);rows=[]
    for i in range(64):
        A=27 if i%2==0 else 30;k=key(rng,A);pt=[[rng.randrange(A) for _ in range(n)] for n in LENGTHS]
        ref=reference({'A':A,'word':k['w'],'law':'B2','label_multiplier':k['mul'],'label_offset':k['off'],'counter':0,'table':[]})
        deck=arr(ref['deck']);readers=arr(ref['read']);acts=arr(sum(ref['actions'],[]));shuffle=arr(ref['S']);out=[]
        for body in pt:
            inp=arr(body);encoded=np.empty(len(body),np.int32)
            rc=lib.codec759(ptr(inp),len(body),ptr(deck),ptr(readers),ptr(acts),ptr(shuffle),A,3,2,0,ptr(encoded));assert rc==0;out.append(encoded.tolist())
        independent=encode(pt,**k);assert out==independent and decode(out,**k)==pt
        rows.append({'index':i,'A':A,'ciphertext_hash':digest(out),'match':True})
    dump('ENCODER_NATIVE_CHECK.json',{'passed':True,'seed':89801103,'packets':64,'rows':rows,'reference_library':str(libpath),'reference_sha256':hashlib.sha256(libpath.read_bytes()).hexdigest(),'seconds':time.monotonic()-t,'scope':'Additional stage6 native reference control; does not replace or regrade the independent stage1 round.'})
    machine('closeout_native_reference',time.monotonic()-t)
if __name__=='__main__':run()
