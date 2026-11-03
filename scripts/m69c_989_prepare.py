"""Serial synthetic setup and frozen natural-seed menu for Noita puzzle tables."""
from m69c_989_common import *
import shutil,hashlib,struct
OLD=ROOT/'results/marathon69_986_20261103'
def java_hash(s):
 h=0
 b=s.encode('utf-16-be')
 for k in range(0,len(b),2):h=(31*h+int.from_bytes(b[k:k+2],'big'))&0xffffffff
 return h if h<2**31 else h-2**32

def menu():
 clock('stage1_menu_before');words=ROOT/'results/marathon67_974_20261103/WORDLIST.txt'
 game=['noita','Noita','NOITA','nolla','Nolla Games','nollagames','eye','eyes','Eye Messages','eye messages','silma','silmä','silmät','salaisuus','noidat','noita silmät','kalevala','Kalevala','sampo','Sampo','kolmisilmä','Kolmisilmä','kolmisilman koipi','minä','mina','Mina','alchemist','the alchemist','the work','the salt','the eye','emerald tablet','as above so below','as below so above','cessation','The End of Everything','end of everything','friendship','peace','greed','knowledge','wisdom','destruction','creation','sun','moon','the sun','the moon','aurinko','kuu','taivas','helvetti','maailma','world seed','new game','New Game Plus','perkele','hämis','Hämis','ukko','Ukko','sauvojen tuntija','wand','wands','gold','kulta','water','vesi','blood','veri','lava','acid','magic','magic numbers','alchemy','great work','the great work','true knowledge','seek knowledge','why are we here','who are you','what do you see','do you see','thank you for playing','Nolla','petri purho','Petri Purho','olli harjola','Olli Harjola','arvi teikari','Arvi Teikari','everything is possible','nothing is impossible','the gods are afraid','the gods are impressed','the gods are enraged','peace with gods','worm blood','parallel world','orb of true knowledge','eleven orbs','thirty three orbs','the end','beginning','secret','secrets','puzzle','seed','random','Random','12345','hello world']
 vals=[str(i)for i in range(100000)];d=datetime.date(2010,1,1);stop=datetime.date(2021,1,1)
 formats=['%Y-%m-%d','%Y%m%d','%d.%m.%Y','%m/%d/%Y','%d/%m/%Y']
 while d<stop:
  vals.extend(d.strftime(f)for f in formats);d+=datetime.timedelta(days=1)
 vals+=words.read_text().splitlines();vals+=game;vals=sorted(set(vals));p=G/'NSM989.txt';p.write_text('\n'.join(vals)+'\n');assert len(vals)>=100000
 negative=[(i,java_hash(s))for i,s in enumerate(vals)if java_hash(s)<0];seen={};entries=[];aliases={}
 for i,h in negative:
  if h not in seen:seen[h]=len(entries);entries.append(dict(menu_index=i,hashCode=h))
  aliases.setdefault(str(h),[]).append(i)
 write(G/'JAVA_NEGATIVE989.json',dict(entries=entries,aliases=aliases))
 out=dict(label='FROZEN_BEFORE_ANY989_PLANT',size=len(vals),sha256=sha(p),serialization='UTF8 sorted distinct strings, one per line, LF terminal newline; exact case preserved',decimal_range=[0,100000],date_range=['2010-01-01','2020-12-31'],date_formats=formats,wordlist=str(words.relative_to(ROOT)),wordlist_sha256=sha(words),wordlist_count=len(words.read_text().splitlines()),game_phrases=game,negative_strings=len(negative),negative_distinct_hashes=len(entries),java_negative_sha256=sha(G/'JAVA_NEGATIVE989.json'),java_nonnegative_strings=len(vals)-len(negative),java_nonnegative_scope='All nonnegative String.hashCode seeds are already inside986 unsigned32 domain; excluded from N menus.',java_alias_rule='Identical signed hashCodes initialize exactly the same64bit Java seed. Pay one representative per hash, retaining every string alias; wrong seed means different effective initialization.',trim_rule='No trimming if full-menu synthetic measurement <=600seconds; otherwise freeze first floor(size*480/measurement) entries in original lexicographic order. Never trim below100000 for Python; drop proposal if this cannot fit.')
 write(R/'NSM989.json',out);clock('stage1_menu_checkpoint',size=len(vals),sha256=out['sha256'],negative_strings=len(negative),negative_hashes=len(entries))

def copy_native():
 # The986 model body is copied verbatim apart from an optional parent RNG.
 src=(ROOT/'scripts/m69_986_sweep.cpp').read_text().replace('#include "m69_986_rng_fast.cpp"','#include "m69c_989_rng.cpp"')
 src=src.replace('const int* check=nullptr):id(ID)','const int* check=nullptr,const RNG* supplied=nullptr):id(ID)').replace('parent(kind,seed){','parent(supplied?*supplied:RNG(kind,seed)){')
 (ROOT/'scripts/m69c_989_menu.cpp').write_text(src+'''\n// Native string-seed adapters. The986 child seeds and complete codec stay unchanged.
struct MenuSeed989 {uint32_t n; uint32_t limbs[64]; int64_t java;};
static const MenuSeed989* menu989=nullptr;
extern "C" void setmenu989(const MenuSeed989* x){menu989=x;}
static RNG parent989(int kind,uint64_t index){
 const auto &m=menu989[index];RNG r(kind,0);
 if(kind==3){
  r.mtinit(19650218U);int i=1,j=0;
  for(int k=0;k<max(624,int(m.n));k++){
   r.mt[i]=(r.mt[i]^((r.mt[i-1]^(r.mt[i-1]>>30))*1664525U))+m.limbs[j]+j;
   if(++i==624){r.mt[0]=r.mt[623];i=1;}if(++j==int(m.n))j=0;
  }
  for(int k=0;k<623;k++){r.mt[i]=(r.mt[i]^((r.mt[i-1]^(r.mt[i-1]>>30))*1566083941U))-i;if(++i==624){r.mt[0]=r.mt[623];i=1;}}
  r.mt[0]=0x80000000U;r.at=624;
 }else r.s=(uint64_t(m.java)^0x5deece66dULL)&((1ULL<<48)-1);
 return r;
}
extern "C" void rngmenu989(int kind,uint64_t index,int n,uint32_t*out){RNG r=parent989(kind,index);for(int i=0;i<n;i++)out[i]=r.next();}
extern "C" void shufflemenu989(int kind,uint64_t index,int*out){RNG r=parent989(kind,index);iota(out,out+83,0);r.shuffle(out,83);}
extern "C" int codecmenu989(int id,uint64_t index,const int* input,int*out,int decode){RNG r=parent989(id%6,index);Key986 k(id,0,nullptr,&r);return k.codec(input,out,decode);}
extern "C" void tablesmenu989(int id,uint64_t index,int*deck,int*actions){RNG r=parent989(id%6,index);Key986 k(id,0,nullptr,&r);copy(k.deck,k.deck+83,deck);for(int a=0;a<27;a++){k.action(a);copy(k.pull[a],k.pull[a]+83,actions+a*83);}}
extern "C" uint64_t sweepmenu989(int id,uint64_t begin,uint64_t end,const int*input,uint32_t*hits,int capacity,uint64_t*stats,double seconds){
 auto start=chrono::steady_clock::now();uint64_t count=0;int text[1027];fill(stats,stats+1031,0);uint64_t s=begin;
 for(;s<end;s++){
  RNG r=parent989(id%6,s);Key986 k(id,0,input,&r);int depth=k.rejected?0:k.codec(input,text,true);stats[3+depth]++;
  if(depth==1027){if(count<(uint64_t)capacity)hits[count]=uint32_t(s);count++;if(count>(uint64_t)capacity){s++;break;}}
  if((s-begin+1)%4096==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){s++;break;}
 }
 stats[0]=s;stats[1]=s-begin;stats[2]=count;return count;
}
''')
 shutil.copyfile(ROOT/'scripts/m69_986_rng_fast.cpp',ROOT/'scripts/m69c_989_rng.cpp')
 t=time.monotonic();subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/m69c_989_menu.cpp'),'-o',str(G/'menu.dylib')],check=True);charge('compile_menu',time.monotonic()-t)
 if not(R/'START989.json').exists():write(R/'START989.json',dict(start_utc=START.isoformat(),limits=dict(awake_seconds=14400,machine_seconds=12000,eye_cutoff_seconds=12000,workers=1),stalls=[],paths=['scripts/m69c_989_*','results/m69c_989_20261103/','notes/MARATHON69_COMPLETION_20261103.md','notes/pending/step989_IDEAS_ROWS.md']))
if __name__=='__main__':stage('stage1_prepare',lambda:(menu(),copy_native()))
