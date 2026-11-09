"""Generate owned S2 exact decoder with one chart-only extension."""
from rc1214_common import *
def build():
 clock('stage3_build_before');disk('compiler');src=(ROOT/'scripts/sk1205_host_afhost.cpp').read_text()
 anchor='struct Key{';helper='''int rcVariant=0;
int rcChart(int b,int x){
 if(!b)return x;
 if(rcVariant==0){int e=2*b+1;while(gcd(e,82)!=1)e++;return(power((x+3*b)%83,e,83)+b*b)%83;}
 if(rcVariant==6)return x;
 if(rcVariant==1)return(b+1)*x%83;
 if(rcVariant==2)return(b+1)*(b+1)*x%83;
 if(rcVariant==5)return mod(power((x+b)%83,81,83)-power(b,81,83),83);
 int e=2*b+1;while(gcd(e,82)!=1)e++;return(rcVariant==3?1:b+1)*power(x,e,83)%83;
}
'''
 assert anchor in src;src=src.replace(anchor,helper+anchor)
 old='charts[b][z]=b?(power((z+3*b)%83,e,83)+b*b)%83:z;';assert old in src;src=src.replace(old,'charts[b][z]=rcChart(b,z);')
 (ROOT/'scripts/rc1214_afhost.cpp').write_text(src)
 src=(ROOT/'scripts/sk1205_host.cpp').read_text().replace('"sk1205_host_afhost.cpp"','"rc1214_afhost.cpp"')
 # The S2 search is unchanged. Pre-union rank/chart images before applying
 # each27-site image, using distributivity of finite unions. Each public body chart is retained.
 src=src.replace(' array<int,30> sites{};', ' #include "rc1214_fast.h"\n array<int,30> sites{};')
 src=src.replace('preOK.fill(false);unionPreSeen.fill(false);', 'fastReset();preOK.fill(false);unionPreSeen.fill(false);')
 src=src.replace('  if(!seen){cache=0;', '  if(!seen&&rcVariant>0&&A==27){cache=fastMask(b,post,j);seen=true;}\n  if(!seen){cache=0;')
 assert src.count('fastReset();')==1 and src.count('cache=fastMask')==1
 old='if(!in)return 7;';assert src.count(old)==1;src=src.replace(old,'if(!in)return 7;if(!(in>>rcVariant))return 8;')
 (ROOT/'scripts/rc1214_solver.cpp').write_text(src)
 subprocess.run(['clang++','-std=c++17','-O3','scripts/rc1214_solver.cpp','-o',str(G/'solver_variant')],check=True)
 clock('stage3_cache_test_build');disk('cache_test_compiler');subprocess.run(['clang++','-std=c++17','-O3','scripts/rc1214_fast_test.cpp','-o',str(G/'cache_test')],check=True)
 from rc1214_workers import wave
 test=wave([dict(tag='cache_equivalence',spec=dict(config=config('CARRY'),ct=[[0]]),cap=60,binary='generated/rc1214/cache_test')],workers=1)[0];assert test['status']=='PASS'
 write(R/'CACHE_EQUIVALENCE1214.json',test)
 write(R/'DECODER_EXTENSION1214.json',dict(status='BUILT',source=pin(ROOT/'scripts/rc1214_solver.cpp'),host=pin(ROOT/'scripts/rc1214_afhost.cpp'),binary=pin(G/'solver_variant'),changes=['Only chart-array initialization delegates to public chart rule0..6.','Input appends a chart identifier after S2 equality classes.','Chart-only image unions use an exact distributive cache; exhaustive sampled phase/image equality audit before pilots. Original unary/Hall/offset/propagate/S2/DFS/search order remains unchanged.'],frozen_source=pin(ROOT/'scripts/sk1205_host.cpp'),full_native_cap=True,one_thread=True))
if __name__=='__main__':build()
