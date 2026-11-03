#include <algorithm>
#include <chrono>
#include <cstdint>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
static int mod(int x){x%=83;return x<0?x+83:x;}
static int pw(int x,int n){int y=1;for(;n;n>>=1,x=x*x%83)if(n&1)y=y*x%83;return y;}
static const string dig[8]={"th","he","in","er","an","re","on","at"};
static vector<int> canonical(int model,const string&s){
 vector<int> v;int word=0;
 for(int i=0;i<(int)s.size();i++){
  int a=s[i]-'a';if(s[i]==' ')a=26;else if(s[i]=='.')a=27;else if(s[i]==',')a=28;else if(s[i]=='?')a=29;
  if(model==2&&a<26&&i+1<(int)s.size()&&s[i+1]==s[i]){v.push_back(28+a);i++;continue;}
  if(model==3){bool hit=false;for(int k=0;k<8;k++)if(s.substr(i,2)==dig[k]){v.push_back(28+k);i++;hit=true;break;}if(hit)continue;}
  v.push_back(a+1);
  if(model==0){auto k=string("aeiou").find(s[i]);if(k!=string::npos)v.push_back(28+k);}
  if(model==1&&a==26)v.push_back(28+word%3);
  word=a==26?0:word+1;
 }return v;
}
static bool check(int model,const vector<int>&zs,int&depth){
 string s;int wanted=-1,word=0;depth=0;
 for(int t=0;t<(int)zs.size();t++){
  int z=zs[t];
  if(wanted>=0){if(z!=wanted)return false;wanted=-1;depth=t+1;continue;}
  if(model==2&&z>=28&&z<=53){s+=string(2,'a'+z-28);}
  else if(model==3&&z>=28&&z<=35){s+=dig[z-28];}
  else {
   if(z<1||z>(model==4?30:27))return false;
   char c=z==27?' ':z==28?'.':z==29?',':z==30?'?':'a'+z-1;s+=c;
   if(model==0){auto k=string("aeiou").find(c);if(k!=string::npos)wanted=28+k;}
   if(model==1&&c==' ')wanted=28+word%3;
   word=c==' '?0:word+1;
  }
  // Canonical greedy tokenization cannot change an earlier completed token.
  // Detect the first contradictory physical unit, allowing a pending audit.
  if(model==2||model==3){auto cs=canonical(model,s);int k=0;while(k<(int)cs.size()&&k<=t&&cs[k]==zs[k])k++;if(k<min((int)cs.size(),t+1)){depth=t;return false;}}
  depth=t+1;
 }
 return wanted<0&&canonical(model,s)==zs;
}
extern "C" int census953(const int*flat,int model,const int*inverses,const int*gvals,int ng,int cap,double seconds,int*keys,uint64_t*stats,int*depths){
 const int L[9]={98,102,117,101,136,123,118,119,113};int off[9]={0};for(int b=1;b<9;b++)off[b]=off[b-1]+L[b-1];
 fill(depths,depths+9,0);fill(stats,stats+4,0);stats[0]=uint64_t(ng)*82*83;int found=0;auto start=chrono::steady_clock::now();
 for(int gi=0;gi<ng;gi++){
  int g=gvals[gi];int rates[9];for(int b=0;b<9;b++)rates[b]=(model==6||model==7)?pw(g,model==6?b*(b+1)/2:(b+1)*(b+1)):1;
  for(int m=1;m<83;m++){int mi=pw(m,81);
   vector<int> base[9];
   for(int b=0;b<9;b++){
    int previous=(model==5&&b)?inverses[83*gi+flat[off[b]-1]]:0,ri=pw(rates[b],81);
    for(int t=0;t<L[b];t++){int y=inverses[83*gi+flat[off[b]+t]];base[b].push_back(mod((y-previous)*mi*(t>=24?ri:1)));previous=y;}
   }
   for(int q=0;q<83;q++){
    if((stats[1]++%4096)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){stats[3]=1;return found;}
    bool legal=true;
    for(int b=0;b<9;b++){
     vector<int>zs=base[b];if(model!=5||b==0)zs[0]=mod(zs[0]-q*mi);
     int d=0;bool ok=check(model,zs,d);depths[b]=max(depths[b],d);legal&=ok;
    }
    if(legal){stats[2]++;if(found>=cap){stats[3]=2;return found;}keys[3*found]=m;keys[3*found+1]=q;keys[3*found+2]=g;found++;}
   }
  }
 }return found;
}
