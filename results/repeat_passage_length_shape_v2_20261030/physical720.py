"""Independent inverse-location supplied-key codec with compiled inner loop."""
import ctypes,pathlib
lib=ctypes.CDLL(str(pathlib.Path(__file__).resolve().parent/'generated/codec720.dylib'));fn=lib.codec720;I=ctypes.c_int;P=ctypes.POINTER(I);fn.argtypes=[I,I,I,I,I,I,P,P,P,P,P,I,I,P,P,P];fn.restype=I
def arr(x):return (I*len(x))(*x)
def verify(p):
 k=p['key'];n=len(k['deck']);A=len(k['read']);d=k['d'];kind={'K0':0,'LF4':1,'RAIL':2}.get(k['kind'],3)
 assert sorted(k['deck'])==list(range(n)) and sorted(k['S'])==list(range(n)) and all(sorted(a)==list(range(n)) for a in k['actions'])
 if 'tapes' in k:
  for tape,action in zip(k['tapes'],k['actions']):
   v=list(range(n))
   for x,y in tape:v[x],v[y]=v[y],v[x]
   assert action==[k['S'][x] for x in v]
 deck=arr(k['deck']);read=arr(k['read']);shuffle=arr(k['S']);actions=arr([x for a in k['actions'] for x in a]);guards=selected=0
 for pt,ct in zip(p['pt'],p['S']):
  for inp,expected,decode in ((pt,ct,0),(ct,pt,1)):
   out=(I*len(inp))();g=I();sel=I();rc=fn(n,A,d,kind,int(k['guard']),k['spare'],deck,read,shuffle,actions,arr(inp),len(inp),decode,out,ctypes.byref(g),ctypes.byref(sel));assert rc==0 and list(out)==expected
   if not decode:guards+=g.value;selected+=sel.value
 assert guards==p['guards'] and selected==p['selected_guards']
 return sum(map(len,p['pt']))
