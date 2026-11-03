"""Copy946 and949, then apply explicit framing-only adapters."""
from frame950_common import *
def author():
 s=(ROOT/'scripts/a27_speed946_engine.cpp').read_text()
 s=s.replace('static const int lens[9]={98,102,117,101,136,123,118,119,113};','static int lens[9]={98,102,117,101,136,123,118,119,113};\nstatic int nseg950=9,total950=1027,offsetmode950=0;')
 s=s.replace('1028','1037').replace('1027','total950')
 # Undo nonconstant initializer damaged by textual generalization.
 s=s.replace('total950=total950','total950=1027').replace('previous942[total950]','previous942[1036]').replace('plain[total950]','plain[1036]')
 s=s.replace('static const int bodyorder936[9]={4,0,1,2,3,5,6,7,8};','static vector<int> bodyorder936={4,0,1,2,3,5,6,7,8};')
 s=s.replace('b<9','b<nseg950')
 start=s.index('extern "C" int labels898(');end=s.index('extern "C" void init932',start)
 s=s[:start]+'''extern "C" void frame950(int n,const int*lengths,int mode){
 nseg950=n;total950=0;offsetmode950=mode;bodyorder936_placeholder:;
 for(int b=0;b<n;b++){lens[b]=lengths[b];offs[b]=total950;total950+=lens[b];}
}
extern "C" int labels898(const int*cipher,const int*,int*out,uint64_t*stats){
 uint64_t checks=0,probes=0;int found=0;
 for(int r=0;r<720;r++)for(int m=1;m<83;m++)for(int off=0;off<83;off++){
  checks++;bool global=false;
  for(int g=0;g<(offsetmode950==1?2:1)&&!global;g++){
   bool all=true;
   for(int b=0;b<nseg950&&all;b++){
    bool body=false;
    for(int d=0;d<(offsetmode950==2?2:1)&&!body;d++){
     int advance=offsetmode950==1?g:d;bool ok=true;
     for(int t=0;t<min(4,lens[b]);t++){probes++;int p=mod83(iroute[r][mod83(invs[m]*(cipher[offs[b]+t]-off))]-t-advance);if(bank[p]<0){ok=false;break;}}
     body|=ok;
    }all&=body;
   }global|=all;
  }
  if(global){out[3*found]=r;out[3*found+1]=m;out[3*found+2]=off;found++;}
 }
 stats[0]=checks;stats[1]=probes;stats[2]=nseg950*4;return found;
}
''' + s[end:]
 # frame config cannot reference body order until declared; preparation selects safe order.
 s=s.replace('bodyorder936_placeholder:;','')
 s=s.replace('static void prepare942(const int*ct){','static void prepare942(const int*ct){\n bodyorder936.clear();for(int b=0;b<nseg950;b++)bodyorder936.push_back(b);\n stable_sort(bodyorder936.begin(),bodyorder936.end(),[](int a,int b){return lens[a]>lens[b];});')
 start=s.index('static int partial942(');end=s.index('extern "C" int eval932',start)
 s=s[:start]+'''// Each segment is an entire continuous chain. Original-body boundaries inside
// it do not exist for caches, delayed actions, naming, or rejection shortcuts.
static int branch950(const int*ct,const int*word,unsigned bound,int*plain,bool allbodies,int forced,int&matched,unsigned&used){
 const unsigned char*acts[30]={};int code=-1;matched=0;used=0;bool unknown=false;
 for(int b:bodyorder936){
  int best[1036],bestn=0;bool valid=false,maybe=false;unsigned bodyused=0;
  int choices=offsetmode950==2?2:1;
  for(int d=0;d<choices&&!valid;d++){
   unsigned char sites[1036];int shift=0,o=offs[b],n=0;bool blocked=false,illegal=false;
   int advance=offsetmode950==2?d:forced;
   for(int t=0;t<lens[b];t++){
    int prior=previous942[o+t],site=prior<0?mod83(initial936[ct[o+t]]-advance):sites[prior];
    for(int a=prior<0?0:prior;a<t;a++){
     int shifted=(site+82)%83;
     if(a<3||!support942[shifted]){site=shifted;continue;}
     int letter=plain[o+a-3];unsigned need=need942(letter);bodyused|=need;
     if((bound&need)!=need){blocked=true;break;}
     if(!acts[letter])acts[letter]=action942(letter,word,code);site=acts[letter][site];
    }
    if(blocked)break;
    sites[t]=site;int idx=bank[site];if(idx<0){illegal=true;break;}
    int letter=idx-shift%alpha;if(letter<0)letter+=alpha;plain[o+t]=letter;n++;
    shift+=letter+1;if(t>=3)shift-=plain[o+t-3]+1;
   }
   if(n>bestn){bestn=n;copy(plain+o,plain+o+n,best);}
   if(!illegal&&!blocked){valid=true;bestn=n;copy(plain+o,plain+o+n,best);}
   if(blocked)maybe=true;
  }
  used|=bodyused;matched+=bestn;copy(best,best+bestn,plain+offs[b]);
  if(!valid&&!maybe)return 0;
  if(!valid){if(!allbodies)return -1;unknown=true;}
 }
 return unknown?-1:1;
}
static int partial942(const int*ct,const int*word,unsigned bound,int*plain,bool allbodies,int&matched,unsigned&used){
 if(offsetmode950!=1)return branch950(ct,word,bound,plain,allbodies,0,matched,used);
 int first[1036],m=0;unsigned u=0;int a=branch950(ct,word,bound,first,allbodies,0,m,u);
 if(a==1){copy(first,first+total950,plain);matched=m;used=u;return 1;}
 int n=0;unsigned v=0;int b=branch950(ct,word,bound,plain,allbodies,1,n,v);matched=max(m,n);used=u|v;
 if(b==1)return 1;return(a<0||b<0)?-1:0;
}
''' +s[end:]
 # Arrays not variable-length in vector signatures; replacement intentional dynamic endpoint.
 (ROOT/'scripts/frame950_engine.cpp').write_text('// Step950 owned framing adaptation; source pin in PINS.json.\n'+s)
 # Independent literal face-position decoder. Its rule construction is byte-for-byte949.
 t=(ROOT/'scripts/engrt949_enum.cpp').read_text();t=t[:t.index('// Always checks every reset body')]
 t=t.replace('static const int lengths[9]','static int lengths[9]').replace('static const int offsets[9]','static int offsets[9]')
 t+='''
static int segments950=9,total950=1027;
extern "C" void config950(int n,const int*l){segments950=n;total950=0;for(int b=0;b<n;b++){lengths[b]=l[b];offsets[b]=total950;total950+=l[b];}}
extern "C" int physical950(int A,int rule,const int*input,const int*k,const int*advance,int decrypt,int*out,int*depth){
 int init[83],reader[83],maps[30][83];initial(A,k,init,reader);pairmap(A,rule,k,maps);bool all=true;
 fill(out,out+total950,-1);
 for(int b=0;b<segments950;b++){
  int position[83];for(int f=0;f<83;f++)position[f]=positive(init[f]-advance[b],83);
  int o=offsets[b];depth[b]=0;
  for(int t=0;t<lengths[b];t++){
   int naming=0;for(int s=max(0,t-3);s<t;s++)naming+=(decrypt?out:input)[o+s]+1;
   if(decrypt){int label=reader[position[input[o+t]]];if(label<0){all=false;break;}out[o+t]=positive(label-naming,A);}
   else{int site=83*((input[o+t]+naming)%A)/A,face=0;while(position[face]!=site)face++;out[o+t]=face;}
   int delayed=t<3?-1:(decrypt?out:input)[o+t-3];
   for(int f=0;f<83;f++){int p=positive(position[f]-1,83);position[f]=delayed<0?p:maps[delayed][p];}
   depth[b]++;
  }
 }
 return all;
}
'''
 (ROOT/'scripts/frame950_independent.cpp').write_text(t)
 # Copy independent Python model without importing949's accounting/path helpers.
 t=(ROOT/'scripts/engrt949_model.py').read_text();t=t[:t.index('def physical(')]
 (ROOT/'scripts/frame950_model.py').write_text(t)

def build():
 for stem in ['engine','independent']:
  p=ROOT/f'scripts/frame950_{stem}.cpp';subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(p),'-o',str(G/f'{stem}.dylib')],check=True,env=os.environ)
 write(R/'BUILD.json',dict(files={stem:dict(source_sha256=sha(ROOT/f'scripts/frame950_{stem}.cpp'),binary_sha256=sha(G/f'{stem}.dylib'))for stem in ['engine','independent']}))
if __name__=='__main__':stage('stage2_author_build',lambda:(author(),build()))
