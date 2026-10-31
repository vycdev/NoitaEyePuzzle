from core752 import *
import ctypes
import place752 as T
from site752 import relocate,seed
lib=ctypes.CDLL(str(G/'filter752.dylib'));lib.filter752.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p];base_es=np.array(ES,np.int32)
def fast_filter(wanted):
 wanted=sorted(map(tuple,wanted));a=np.array(wanted,np.int32).reshape(-1,3);o=np.zeros(len(a),np.int32);lib.filter752(base_es.ctypes.data,len(base_es),a.ctypes.data,len(a),o.ctypes.data)
 return [h for h,k in zip(wanted,o) if not k],[dict(site=h,reason='CONFLICT' if k==1 else 'RUN24') for h,k in zip(wanted,o) if k]
def control():
 t0=time.monotonic();tests=[]
 for w in (2,4):
  for family in ('BIN','SHIFT'):
   for z in range(8):
    wanted=relocate(S.getplan(w)['sites'],family,seed('native_filter_control',w,family,z));a=fast_filter(wanted);b=T.fast_filter(wanted);assert a==b,(w,family,z);tests.append(dict(w=w,family=family,seed=z,accepted=len(a[0]),lost=len(a[1]),hash=objsha(a)))
 # Full-size controls against unedited750, including every rejected-site reason and order.
 for w,family in ((2,'BIN'),(4,'SHIFT')):
  wanted=relocate(S.getplan(w)['sites'],family,seed('native_filter_vs750',w,family));a=fast_filter(wanted);b=Geo.plan(0,'CONTROL',wanted);assert a[0]==b['sites'];assert a[1]==[dict(site=tuple(x['site']),reason=x['reason']) for x in b['lost']]
 save('NATIVE_FILTER_CONTROL.json',dict(status='PASS',full_size_python_cases=32,full_size_unedited750_cases=2,source_sha256=sha(P/'filter752.cpp'),tests=tests,seconds=time.monotonic()-t0,all_values_and_rejection_reasons_equal=True));print('PASS',flush=True)
def main():
 assert load(P/'NATIVE_FILTER_CONTROL.json')['status']=='PASS';T.fast_filter=fast_filter;orig=T.make_plan;cache={}
 def plan(w,family,trial):
  if family=='PERMUTED' and w==2:
   if w not in cache:cache[w]=orig(w,family,trial)
   return copy.deepcopy(cache[w])
  return orig(w,family,trial)
 T.make_plan=plan;T.placement()
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='control':control()
 else:main()
