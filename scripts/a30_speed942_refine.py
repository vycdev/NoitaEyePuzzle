"""Apply the pre-frozen exact memoization combination to the owned engine."""
from a30_speed942_common import *
def refine():
 p=ROOT/'scripts/a30_speed942_engine.cpp';s=p.read_text();marker='extern "C" void search932('
 helpers=r'''
// Count cache is independent of ciphertext, and invalidated on all count inputs.
static int countfixed942[6],countdomain942=-1;
static vector<uint64_t> countmemo942;
static vector<int> labelcache942;
static vector<uint64_t> prefix942;
static uint64_t count942(int r,int depth,int low){
 if(depth==6)return 1;if(low>countdomain942)return 0;
 auto&ans=countmemo942[(r*7+depth)*32+low];if(ans!=UINT64_MAX)return ans;ans=0;
 int j=col[r][depth],lower=low+(depth>0&&col[r][depth-1]>j);
 if(countfixed942[j]>=0){int x=countfixed942[j];if(x>=lower&&x<countdomain942)ans=count942(r,depth+1,x);}
 else for(int x=lower;x<countdomain942;x++)ans+=count942(r,depth+1,x);
 return ans;
}
static void counts942(const int*labels,int nl,const int*fixed,int domain){
 bool changed=countdomain942!=domain||!equal(fixed,fixed+6,countfixed942);
 if(changed){countdomain942=domain;copy(fixed,fixed+6,countfixed942);countmemo942.assign(720*7*32,UINT64_MAX);}
 if(changed||labelcache942.size()!=size_t(3*nl)||!equal(labels,labels+3*nl,labelcache942.begin())){
  labelcache942.assign(labels,labels+3*nl);prefix942.assign(nl+1,0);
  for(int i=0;i<nl;i++)prefix942[i+1]=prefix942[i]+count942(labels[3*i],0,0);
 }
}
'''
 s=s.replace(marker,helpers+'\n'+marker)
 a=s.index(' vector<uint64_t>memoall');b=s.index('  start936(r,mul,aff);',a)
 s=s[:a]+''' counts942(labels,nl,fixed,domain);
 int firstlabel=int(upper_bound(prefix942.begin(),prefix942.end(),lo)-prefix942.begin())-1;
 for(int li=max(0,firstlabel);li<nl;li++){
  offset=prefix942[li];if(offset>=hi)break;
  int r=labels[3*li],mul=labels[3*li+1],aff=labels[3*li+2];
  auto count=[&](int d,int low){return count942(r,d,low);};
  uint64_t total=prefix942[li+1]-offset;
'''+s[b:]
 s=s.replace('  array<unordered_set<uint32_t>,64>failed;vector<unsigned>masks;',r'''
  array<unordered_set<uint32_t>,64>failed;vector<unsigned>masks;
  bool signature_ready=false;vector<unsigned char>possible(7*1728,0);
  vector<vector<int>>signature_plain(1728);
''')
 anchor='   if(MODE942==1||MODE942==2){'
 special=r'''
   if(selected932==2){
    // First try the keyword-independent part of every body, before preparing
    // signature memoization. An impossible label has no signature work.
    if(!signature_ready){
     int matched;unsigned used;stats932[6]++;
     int result=partial942(ct,word,mask,plain,true,matched,used);
     if(result==0){uint64_t n=last-first;stats932[0]+=n;stats932[1]+=n;stats932[2]++;depths936[matched]+=n;return;}
     for(int c=0;c<1728;c++){
      if((c&63)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap){capped=true;return;}
      int w[6],v=c;bool allowed=true;
      for(int j=5;j>=0;j--){int radix=j<3?3:4;w[j]=v%radix;v/=radix;if(fixed[j]>=0&&fixed[j]%radix!=w[j])allowed=false;}
      if(!allowed)continue;
      stats932[6]++;result=partial942(ct,w,63,plain,false,matched,used);
      if(result!=1)continue;
      signature_plain[c].assign(plain,plain+1027);int prefix=0;possible[0]=1;
      for(int d=0;d<6;d++){int j=col[r][d],radix=j<3?3:4;prefix=prefix*radix+w[j];possible[(d+1)*1728+prefix]=1;}
     }
     signature_ready=true;
    }
    int prefix=0;for(int d=0;d<depth;d++){int j=col[r][d],radix=j<3?3:4;prefix=prefix*radix+word[j]%radix;}
    if(!possible[depth*1728+prefix]){uint64_t n=last-first;stats932[0]+=n;stats932[1]+=n;stats932[2]++;return;}
    if(depth==6){int c=code923(word);stats932[0]++;stats932[3]++;stats932[4]++;stats932[5]+=1027;depths936[1027]++;emit(word,mul,aff,signature_plain[c].data(),1);return;}
   }
   else if(MODE942==1||MODE942==2){'''
 s=s.replace(anchor,special)
 p.write_text(s)
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(p),'-o',str(G/'engine.dylib')],check=True)
 write(R/'ENGINE_SELECTION.json',dict(chosen='LAZY_ALL+count_prefix_cache+H3_signature_memo',mode=2,source_sha256=sha(p),binary_sha256=sha(G/'engine.dylib'),before_stage2=True,plan_sha256=sha(R/'SPEED_PLAN.md')))
if __name__=='__main__':stage('stage1_build_combination',refine)
