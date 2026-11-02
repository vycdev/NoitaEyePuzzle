#include <algorithm>
#include <chrono>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
int main(int argc,char**argv){
 int N=atoi(argv[1]),A=atoi(argv[2]),H=atoi(argv[3]),target=atoi(argv[4]);
 int F=N/2;mt19937_64 rng(stoull(argv[5]));long long draws=0,ok=0;
 auto start=chrono::steady_clock::now();vector<int> v(N),S(N),f,n,r,sf,sn,xf,xn,path;vector<bool> isF(N),isR(N);
 cout<<"[";bool comma=false;
 while(ok<target){
  if(++draws%100000==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>150)break;
  iota(v.begin(),v.end(),0);shuffle(v.begin(),v.end(),rng);f.assign(v.begin(),v.begin()+F);n.assign(v.begin()+F,v.end());r=f;shuffle(r.begin(),r.end(),rng);r.resize(A);
  fill(isF.begin(),isF.end(),false);fill(isR.begin(),isR.end(),false);for(int p:f)isF[p]=true;for(int p:r)isR[p]=true;
  sf=f;sn=n;shuffle(sf.begin(),sf.end(),rng);shuffle(sn.begin(),sn.end(),rng);
  for(int j=0;j<F;j++)S[f[j]]=sf[j];for(int j=0;j<N-F;j++)S[n[j]]=sn[j];
  xf=f;xn=n;shuffle(xf.begin(),xf.end(),rng);shuffle(xn.begin(),xn.end(),rng);int k=0;
  for(int j=0;j<F;j++)if(uniform_int_distribution<int>(0,999999999)(rng)<15673386){swap(S[xf[j]],S[xn[j]]);k++;}
  path.clear();int p=0,nf=0,rv=0,nv=0,x=0;
  do{path.push_back(p);if(isF[p]){nf++;rv+=isR[p];}else nv++;
   if(nf==H)break;if(isF[p]&&!isF[S[p]])x++;p=S[p];
  }while(p!=0);
  if(nf!=H)continue;bool pass=true;for(int z:r)if(isR[S[z]]&&find(path.begin(),path.end(),z)==path.end()){pass=false;break;}
  if(!pass)continue;ok++;if(comma)cout<<",";comma=true;cout<<"["<<(isR[0]?0:isF[0]?1:2)<<","<<rv<<","<<nv<<","<<x<<","<<k<<"]";
 }
 cout<<"]\n";cerr<<"{\"draws\":"<<draws<<",\"accepted\":"<<ok<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
