#include <vector>
#include <array>
#include <algorithm>
#include <numeric>
#include <random>
#include <cmath>
#include <cstdint>
using namespace std;
extern "C" unsigned long long brute869(int N,int A,int d,int r,int gap,const int* read,const int* actions){
 int n=gap+d+1;unsigned long long hits=0,total=1;for(int k=0;k<n;k++)total*=A;vector<int>x(n);
 for(unsigned long long code=0;code<total;code++){
  auto z=code;for(int j=0;j<n;j++){x[j]=z%A;z/=A;}
  int l=x[d]+r*d,h=x[gap+d]+r*d;for(int j=0;j<d;j++){l+=r*x[j];h+=r*x[gap+j];}l%=A;h%=A;
  int p=read[h];for(int j=gap-1;j>=0;j--)p=actions[x[j]*N+p];hits+=p==read[l];
 }return hits;
}
// Exact ideal uniform independent-bank law via positive gap compositions.
static vector<int> bank869(mt19937_64 &rng,int A){
 vector<int>v(82-A);iota(v.begin(),v.end(),0);shuffle(v.begin(),v.end(),rng);v.resize(A-1);sort(v.begin(),v.end());v.push_back(82-A);
 vector<int>b;int at=rng()%83,old=-1;for(int c:v){b.push_back(at);at=(at+2+c-old-1)%83;old=c;}return b;
}
static void red869(const vector<int>&bank,int sxn,int syn,int spread,double*out){
 int A=bank.size();bool isin[83]={};for(int p:bank)isin[p]=true;vector<int>x,y;for(int p=0;p<83;p++)(isin[p]?x:y).push_back(p);
 vector<int>sx,sy;for(int i=0;i<sxn;i++)sx.push_back(x[spread?i*x.size()/sxn:i]);for(int i=0;i<syn;i++)sy.push_back(y[spread?i*y.size()/syn:i]);
 double v[83],w[83];for(int p=0;p<83;p++)v[p]=isin[p];
 for(int g=0;g<12;g++){
  for(int p=0;p<83;p++)w[p]=v[(p+1)%83];copy(w,w+83,v);
  for(auto *sup:{&sx,&sy}){int n=sup->size(),m=min(3,n/2);if(n<2)continue;double alpha=2.*m/n,total=0;for(int p:*sup)total+=w[p];for(int p:*sup)v[p]=(1-alpha)*w[p]+alpha*(total-w[p])/(n-1);}
  double sum=0;for(int p:bank)sum+=v[p];out[g]=sum/(A*A);
 }
}
extern "C" void redraw869(const int*b,int A,int sx,int sy,int spread,double*out){red869(vector<int>(b,b+A),sx,sy,spread,out);}
extern "C" void mass869(int A,int n,uint64_t seed,int*counts,double*mins,double*maxs,int*front){
 mt19937_64 rng(seed);fill(counts,counts+4,0);fill(mins,mins+3,1e100);fill(maxs,maxs+3,-1e100);fill(front,front+100,0);double v[12];int opp[]={1009,1000,991};
 for(int t=0;t<n;t++){
  auto b=bank869(rng,A);red869(b,14,13,0,v);double a=v[1]*opp[0],c=v[2]*opp[1],e=v[3]*opp[2];bool in=a>=2&&a<=8&&c>=3&&c<=15&&e>=18&&e<=34;counts[0]+=in;
  counts[1]+=a>=2&&a<=8;counts[2]+=e>=18&&e<=34;counts[3]+=c>=3&&c<=15;
  double val[]={a,c,e};for(int j=0;j<3;j++){mins[j]=min(mins[j],val[j]);maxs[j]=max(maxs[j],val[j]);}
  int k=min(99,max(0,int(e)));front[k]++;
 }
}
extern "C" void heur869(int A,int sx,int sy,int spread,int n,uint64_t seed,int*best,double*spec,double*front){
 mt19937_64 rng(seed);fill(front,front+51,1e100);double bestloss=1e100;vector<int>b=bank869(rng,A);double z[12],cur[12];
 auto loss=[&](double*v){double a=v[1]*1009,c=v[2]*1000,e=v[3]*991;return pow(max(0.,a-7.0),2)+pow(max(0.,2.-a),2)+pow(max(0.,c-14.),2)+pow(max(0.,3.-c),2)+pow(max(0.,21.-e),2)+pow(max(0.,e-32.),2);};
 red869(b,sx,sy,spread,cur);double cost=loss(cur);
 for(int t=0;t<n;t++){
  if(t%2000==0){b=bank869(rng,A);red869(b,sx,sy,spread,cur);cost=loss(cur);}
  auto q=b;int i=rng()%A,p=rng()%83;bool ok=true;for(int j=0;j<A;j++)if(j!=i&&(q[j]==p||q[j]==(p+1)%83||q[j]==(p+82)%83))ok=false;if(!ok)continue;q[i]=p;sort(q.begin(),q.end());red869(q,sx,sy,spread,z);double cc=loss(z);double temp=4.*(1-(t%2000)/2000.)+.05;
  if(cc<cost||generate_canonical<double,53>(rng)<exp((cost-cc)/temp)){b=q;copy(z,z+12,cur);cost=cc;}
  int g4=min(50,max(0,int(z[3]*991)));front[g4]=min(front[g4],z[1]*1009);
  if(cc<bestloss){bestloss=cc;copy(q.begin(),q.end(),best);copy(z,z+12,spec);}
 }
}
static void exact234(const vector<int>&b,const vector<int>&inv,int A,double*out,bool fourth){
 int base[83]={};for(int p:b)base[p]=1;long long v[83],w[83];for(int p=0;p<83;p++)v[p]=base[p];
 for(int g=1;g<=3;g++){
  fill(w,w+83,0);for(int a=0;a<A;a++)for(int p=0;p<83;p++)w[p]+=v[inv[a*83+p]];copy(w,w+83,v);
  if(g>=2){long long n=0;for(int p:b)n+=v[p];out[g-2]=n/pow(double(A),g+2);}
 }
 if(!fourth)return;
 vector<long long> dp(A*83),next(A*83);for(int p=0;p<83;p++)dp[p]=base[p];
 for(int layer=0;layer<4;layer++){
  fill(next.begin(),next.end(),0);
  for(int a=0;a<A;a++)for(int s=0;s<A;s++){int target=(s+a)%A;for(int p=0;p<83;p++)next[target*83+p]+=dp[s*83+inv[a*83+p]];}
  dp.swap(next);
 }
 long long n=0;for(int s=0;s<A;s++)n+=dp[s*83+b[(s+3)%A]];out[2]=n/pow(double(A),5);
}
extern "C" void exact234869(const int*b,int A,const int*pull,double*out){
 vector<int> inv(A*83);for(int a=0;a<A;a++)for(int p=0;p<83;p++)inv[a*83+pull[a*83+p]]=p;exact234(vector<int>(b,b+A),inv,A,out,true);
}
extern "C" void true_mass869(int A,int n,uint64_t seed,int*counts,double*mins,double*maxs){
 mt19937_64 rng(seed);fill(counts,counts+4,0);fill(mins,mins+3,1e100);fill(maxs,maxs+3,-1e100);
 for(int t=0;t<n;t++){
  auto b=bank869(rng,A);bool isin[83]={};for(int p:b)isin[p]=true;vector<int>sx,sy;for(int p=0;p<83;p++)if(isin[p]){if(sx.size()<14)sx.push_back(p);}else if(sy.size()<13)sy.push_back(p);
  vector<int> inv(A*83);for(int a=0;a<A;a++){
   int P[83];iota(P,P+83,0);
   for(auto sup:{sx,sy}){shuffle(sup.begin(),sup.end(),rng);for(int j=0;j<3;j++)swap(P[sup[2*j]],P[sup[2*j+1]]);}
   for(int p=0;p<83;p++)inv[a*83+(P[p]+1)%83]=p;
  }
  double z[3]={};exact234(b,inv,A,z,false);z[0]*=1009;z[1]*=1000;
  for(int j=0;j<2;j++){mins[j]=min(mins[j],z[j]);maxs[j]=max(maxs[j],z[j]);}
  bool lo=z[0]>=2&&z[0]<=8,mid=z[1]>=3&&z[1]<=15;counts[1]+=lo;counts[2]+=mid;
  if(lo&&mid){counts[3]++;exact234(b,inv,A,z,true);z[2]*=991;mins[2]=min(mins[2],z[2]);maxs[2]=max(maxs[2],z[2]);counts[0]+=z[2]>=18&&z[2]<=34;}
 }
}

extern "C" void heurbox869(int A,int sx,int sy,int spread,int n,uint64_t seed,int*best,double*spec,double*front){
 mt19937_64 rng(seed);fill(front,front+51,1e100);double bestloss=1e100;vector<int>b=bank869(rng,A);double z[12],cur[12];
 auto loss=[&](double*v){double a=v[1]*1009,c=v[2]*1000,e=v[3]*991;return pow(max(0.,a-8.0),2)+pow(max(0.,2.-a),2)+pow(max(0.,c-15.),2)+pow(max(0.,3.-c),2)+pow(max(0.,18.-e),2)+pow(max(0.,e-34.),2);};
 red869(b,sx,sy,spread,cur);double cost=loss(cur);
 for(int t=0;t<n;t++){
  if(t%2000==0){b=bank869(rng,A);red869(b,sx,sy,spread,cur);cost=loss(cur);}
  auto q=b;int i=rng()%A,p=rng()%83;bool ok=true;for(int j=0;j<A;j++)if(j!=i&&(q[j]==p||q[j]==(p+1)%83||q[j]==(p+82)%83))ok=false;if(!ok)continue;q[i]=p;sort(q.begin(),q.end());red869(q,sx,sy,spread,z);double cc=loss(z);double temp=4.*(1-(t%2000)/2000.)+.05;
  if(cc<cost||generate_canonical<double,53>(rng)<exp((cost-cc)/temp)){b=q;copy(z,z+12,cur);cost=cc;}
  int g4=min(50,max(0,int(z[3]*991)));front[g4]=min(front[g4],z[1]*1009);
  if(cc<bestloss){bestloss=cc;copy(q.begin(),q.end(),best);copy(z,z+12,spec);}
 }
}
extern "C" unsigned long long brute_start869(int N,int A,int d,int r,int gap,int t,const int*read,const int*actions){
 int n=t+gap+1;unsigned long long hits=0,total=1;for(int j=0;j<n;j++)total*=A;vector<int>x(n);
 for(unsigned long long code=0;code<total;code++){
  auto z=code;for(int j=0;j<n;j++){x[j]=z%A;z/=A;}int a=x[t],b=x[t+gap];
  for(int j=max(0,t-d);j<t;j++)a+=r*(x[j]+1);for(int j=max(0,t+gap-d);j<t+gap;j++)b+=r*(x[j]+1);a%=A;b%=A;
  int p=read[b];for(int j=t+gap-1;j>=t;j--)p=j<d?(p+1)%N:actions[x[j-d]*N+p];hits+=p==read[a];
 }return hits;
}
static void finite234(const vector<int>&b,const vector<int>&inv,int A,double*out,bool fourth){
 double stat[3]={};exact234(b,inv,A,stat,fourth);int base[83]={};for(int p:b)base[p]=1;long long q1[83]={},q2[83]={};
 for(int a=0;a<A;a++)for(int p=0;p<83;p++)q1[p]+=base[inv[a*83+p]];
 for(int a=0;a<A;a++)for(int p=0;p<83;p++)q2[p]+=q1[inv[a*83+p]];
 double s2=0,s3=0,s1m=0,s2m=0,s1m2=0;for(int p:b){s2+=base[(p+81)%83];s3+=base[(p+80)%83];s1m+=q1[(p+82)%83]/double(A);s2m+=q1[(p+81)%83]/double(A);s1m2+=q2[(p+82)%83]/double(A*A);}
 out[0]=982*stat[0]+9*(2*s2+s1m)/(A*A);out[1]=973*stat[1]+9*(s3+s2m+s1m2)/(A*A);
 if(!fourth)return;
 double prefix=0;vector<long long>dp(A*83),next(A*83);for(int p=0;p<83;p++)dp[p]=base[p];
 for(int h=1;h<=3;h++){
  fill(next.begin(),next.end(),0);for(int a=0;a<A;a++)for(int s=0;s<A;s++)for(int p=0;p<83;p++)next[((s+a)%A)*83+p]+=dp[s*83+inv[a*83+p]];dp.swap(next);
  long long hits=0;for(int s=0;s<A;s++)hits+=dp[s*83+(b[(s+h-1)%A]+83-(4-h))%83];prefix+=hits/pow(double(A),h+1);
 }
 out[2]=964*stat[2]+9*prefix;
}
extern "C" void finite234869(const int*b,int A,const int*pull,double*out){vector<int>inv(A*83);for(int a=0;a<A;a++)for(int p=0;p<83;p++)inv[a*83+pull[a*83+p]]=p;finite234(vector<int>(b,b+A),inv,A,out,true);}
extern "C" void finite_mass869(int A,int n,uint64_t seed,int*counts,double*mins,double*maxs){
 mt19937_64 rng(seed);fill(counts,counts+4,0);fill(mins,mins+3,1e100);fill(maxs,maxs+3,-1e100);
 for(int t=0;t<n;t++){
  auto b=bank869(rng,A);bool isin[83]={};for(int p:b)isin[p]=true;vector<int>sx,sy;for(int p=0;p<83;p++)if(isin[p]){if(sx.size()<14)sx.push_back(p);}else if(sy.size()<13)sy.push_back(p);
  vector<int>inv(A*83);for(int a=0;a<A;a++){int P[83];iota(P,P+83,0);for(auto sup:{sx,sy}){shuffle(sup.begin(),sup.end(),rng);for(int j=0;j<3;j++)swap(P[sup[2*j]],P[sup[2*j+1]]);}for(int p=0;p<83;p++)inv[a*83+(P[p]+1)%83]=p;}
  double z[3]={};finite234(b,inv,A,z,false);for(int j=0;j<2;j++){mins[j]=min(mins[j],z[j]);maxs[j]=max(maxs[j],z[j]);}
  bool lo=z[0]>=2&&z[0]<=8,mid=z[1]>=3&&z[1]<=15;counts[1]+=lo;counts[2]+=mid;
  if(lo&&mid){counts[3]++;finite234(b,inv,A,z,true);mins[2]=min(mins[2],z[2]);maxs[2]=max(maxs[2],z[2]);counts[0]+=z[2]>=18&&z[2]<=34;}
 }
}
