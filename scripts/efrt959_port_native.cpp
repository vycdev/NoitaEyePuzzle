#include <algorithm>
#include <chrono>
#include <numeric>
#include <vector>
using namespace std;
static int mod(int x){x%=83;return x<0?x+83:x;}
static int reader(int r){return 83*r/30;}
static void reconstruct(int model,int u,int v,int *position,int *inverse){
 vector<int> a{u};if(v!=u)a.push_back(v);for(int i=0;i<30;i++)if(i!=u&&i!=v)a.push_back(i);
 int rank[30];for(int i=0;i<30;i++)rank[a[i]]=i;
 vector<int> base(83),D;iota(base.begin(),base.end(),0);
 stable_sort(base.begin(),base.end(),[&](int x,int y){return rank[x%30]!=rank[y%30]?rank[x%30]<rank[y%30]:x/30<y/30;});
 if(model==0||model==4)D=base;
 if(model==1||model==5){for(int i=0;i<83;i+=2)D.push_back(base[i]);for(int i=81;i>=1;i-=2)D.push_back(base[i]);}
 if(model==2){for(int i=0;i<83;i+=3)D.push_back(base[i]);for(int i=82;i>=1;i-=3)D.push_back(base[i]);for(int i=2;i<83;i+=3)D.push_back(base[i]);}
 if(model==3||model==6)for(int i=0;i<83;i++)D.push_back(base[(i*i*i)%83]);
 for(int i=0;i<83;i++)position[D[i]]=i;
 fill(inverse,inverse+83,-1);
 for(int letter=0;letter<30;letter++){int r=rank[letter]+1;int delta=model==0?r:model==1?3*(r-1)+1:model==2?r*r:r*r*r;inverse[mod(delta)]=letter;}
}
static void move_deck(int model,int rank,int u,int v,vector<int>&d,const vector<int>&bank,const vector<int>&other){
 if(model==4||model==5){
  rotate(d.begin(),d.begin()+1,d.end());
  for(auto &g:{bank,other}){
   int n=g.size();if(model==4)swap(d[g[rank%n]],d[g[(rank+u+v+1)%n]]);
   else{n=min(n,2+2*(rank%12));for(int j=0;j<n/2;j++)swap(d[g[j]],d[g[n-1-j]]);}
  }
 }else{int site=reader(rank),x=d[site];d.erase(d.begin()+site);d.insert(d.begin(),x);rotate(d.begin(),d.begin()+1,d.end());}
}
static void move_positions(int model,int rank,int u,int v,int*p,const vector<int>&bank,const vector<int>&other,const int*br){
 for(int face=0;face<83;face++){
  int s=p[face];
  if(model==4||model==5){s=mod(s-1);auto &g=br[s]>=0?bank:other;int i=find(g.begin(),g.end(),s)-g.begin(),n=g.size();
   if(model==4){int a=rank%n,b=(rank+u+v+1)%n;if(i==a)s=g[b];else if(i==b)s=g[a];}
   else{int n2=min(n,2+2*(rank%12));if(i<n2)s=g[n2-1-i];}
  }else{int site=reader(rank);s=s==site?82:s<site?s:s-1;}
  p[face]=s;
 }
}
extern "C" int census954(const int*cipher,const int*lengths,int bodies,int model,const int*positions,const int*inverse,int reverse,int cap,double seconds,int*keys,int*texts,unsigned long long*stats,unsigned long long*depths){
 auto start=chrono::steady_clock::now();int N=0;for(int b=0;b<bodies;b++)N+=lengths[b];
 fill(stats,stats+4,0);stats[0]=900*83;fill(depths,depths+bodies*1028,0);
 vector<int>bank,other;int br[83];fill(br,br+83,-1);for(int r=0;r<30;r++){bank.push_back(reader(r));br[reader(r)]=r;}for(int s=0;s<83;s++)if(br[s]<0)other.push_back(s);
 int count=0;vector<int>pt(N);
 for(int ordinal=0;ordinal<900;ordinal++){
  int kw=reverse?899-ordinal:ordinal,u=kw/30,v=kw%30,pp[83],ii[83];if(reverse)reconstruct(model,u,v,pp,ii);
  const int*P=reverse?pp:positions+kw*83,*I=reverse?ii:inverse+kw*83;
  int order[30],oi=0;order[oi++]=u;if(v!=u)order[oi++]=v;for(int a=0;a<30;a++)if(a!=u&&a!=v)order[oi++]=a;
  for(int index=0;index<83;index++){
   int q=reverse?82-index:index;stats[1]++;bool good=true;int off=0;
   for(int b=0;b<bodies;b++){
    int previous=q,j=0;vector<int>d(83);int pos[83];if(model>=4){for(int f=0;f<83;f++)pos[f]=mod(P[f]-q);for(int f=0;f<83;f++)d[pos[f]]=f;}
    for(;j<lengths[b];j++){
     int y=cipher[off+j];
     if(model<4){int x=P[y],a=I[mod(x-previous)];if(a<0)break;pt[off+j]=a;previous=x;}
     else{int s=reverse?pos[y]:int(find(d.begin(),d.end(),y)-d.begin()),rank=br[s];if(rank<0)break;pt[off+j]=order[rank];if(reverse)move_positions(model,rank,u,v,pos,bank,other,br);else move_deck(model,rank,u,v,d,bank,other);}
    }
    depths[b*1028+j]++;if(j<lengths[b])good=false;off+=lengths[b];
   }
   if(good){stats[2]++;if(count>=cap){stats[3]=2;return count;}keys[count*3]=u;keys[count*3+1]=v;keys[count*3+2]=q;copy(pt.begin(),pt.end(),texts+count*N);count++;}
  }
  if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){stats[3]=1;return count;}
 }
 return count;
}
