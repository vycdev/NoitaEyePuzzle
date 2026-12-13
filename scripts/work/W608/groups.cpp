// Development only. Read one stratum of runos per invocation, ranked A=0.
#include <iostream>
#include <algorithm>
#include <vector>
#include <string>
using namespace std;
struct Stats {int best=87,k=-1,pos=-1,forward=0,fk=-1,fp=-1; long long small=0;};
Stats stats[58][58];
int width[58],base[58],z[58][100],dummy;
int main(int argc,char** argv){
 const int prefix=stoi(argv[1]);
 int m=0;
 for(int w=5;w<=12;w++)for(int a=1;a<=min(w,8);a++){
   width[m]=w; base[m]=a; m++;
 }
 if(m!=58)return 1;
 int k;string s;
 while(cin>>k>>s){
  vector<int> data;
  for(char c:s)data.push_back(c-'A');
  for(int pos=0;pos+98<=int(s.size());pos++){
   const int *x=&data[pos+1];
   // Scatter plaintext, once per group. Clip at 97 for
   // the shortest panel. The 80-cell result never uses this tail.
   for(int g=0;g<m;g++){
    int w=width[g],a=base[g],t=a;
    for(int i=0;i<97;i+=w){
     int l=min(w,97-i),r=(l-t%l)%l;
     t=a;
     for(int j=0;j<l;j++){
      z[g][i+r]=x[i+j];
      if(++r==l)r=0;
      t+=(j+1)*x[i+j];
     }
    }
   }
   for(int g=0;g<m;g++)for(int h=0;h<m;h++)if(h!=g){
    auto &b=stats[g][h];
    int l=0;
    while(l<86 && z[g][l]==z[h][l])l++;
    if(l>b.forward){b.forward=l;b.fk=k;b.fp=pos;}
    const int *y=z[g];
    int w=width[h],a=base[h],shift=a,loss=0;
    for(int i=0;i<prefix && loss<=max(2,b.best);i+=w){
     int r=(w-shift%w)%w;
     shift=a;
     for(int j=0;j<w;j++){
      int v=y[i+r];
      loss+=i+j<prefix && v!=x[i+j];
      shift+=(j+1)*v;
      if(++r==w)r=0;
     }
    }
    if(loss<b.best){b.best=loss;b.k=k;b.pos=pos;}
    if(loss<=2){
     b.small++;
     cerr<<g<<" "<<h<<" "<<k<<" "<<pos<<" "<<loss<<"\n";
    }
   }
  }
 }
 for(int g=0;g<m;g++)for(int h=0;h<m;h++)if(h!=g){
   auto &b=stats[g][h];
   cout<<g<<" "<<h<<" "<<b.best<<" "<<b.k<<" "<<b.pos<<" "<<b.forward<<" "<<b.fk<<" "<<b.fp<<" "<<b.small<<"\n";
 }
}
