from common894 import *
LIB=C.CDLL(str(G/'inverse_fast894.dylib'))
LIB.inverse_fast894.argtypes=[C.c_void_p,C.c_int]+[C.c_void_p]*4+[C.c_int]*3+[C.c_void_p]*2
ints=lambda x:(C.c_int*len(x))(*x)
def fast(cipher,k,kind):
 assert k['d']==3 and (kind==0 and not k.get('guard')and k['kind']=='IRREG' or kind==1 and k['guard']and k['window']==3 and k.get('form',0)==0),'UNSUPPORTED_FAST_INVERSE'
 out=(C.c_int*len(cipher))();stats=(C.c_int*2)();rc=LIB.inverse_fast894(ints(cipher),len(cipher),ints(k['deck']),ints(k['read']),ints(sum(k['actions'],[])),ints(k['S']),len(k['read']),kind,k.get('spare',-1),out,stats);assert rc==0,('FAST_INVERSE',rc)
 return list(out),stats[0],stats[1]
def fast_i(cipher,k):
 p,g,s=fast(cipher,k,0);assert s==0;return p,g
def fast_k(cipher,k):return fast(cipher,k,1)
