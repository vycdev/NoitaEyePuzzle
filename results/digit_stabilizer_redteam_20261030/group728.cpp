#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
using namespace std;
using P=array<int,5>; using T=array<int,3>;
int main(int argc,char**argv){
 int n=atoi(argv[1]); string mode=argv[2], shape=argv[3];
 vector<T> s; bool occ[5][5][5]={};
 for(int a=0;a<n;a++)for(int b=0;b<n;b++)for(int c=0;c<n;c++){
  bool v=shape=="full" || (shape=="single" && a==0&&b==0&&c==0) || (shape=="asym" && a==0&&b==0&&c<2) || (shape=="native" && 25*a+5*b+c<83);
  if(v){s.push_back({a,b,c});occ[a][b][c]=true;}
 }
 vector<P> ps; P p={0,1,2,3,4}; do{ps.push_back(p);}while(next_permutation(p.begin(),p.begin()+n));
 long long count=0;
 for(auto a:ps)for(auto b:ps)for(auto c:ps){bool ok=true;
  if(mode=="set") {vector<T> out; for(auto t:s)out.push_back({a[t[0]],b[t[1]],c[t[2]]});sort(out.begin(),out.end());ok=(out==s);}
  else { // inverse occupancy equality, over all cells, no reliance on transformed list
   P ia,ib,ic;for(int i=0;i<n;i++){ia[a[i]]=i;ib[b[i]]=i;ic[c[i]]=i;}
   for(int x=0;x<n&&ok;x++)for(int y=0;y<n&&ok;y++)for(int z=0;z<n;z++)if(occ[x][y][z]!=occ[ia[x]][ib[y]][ic[z]]){ok=false;break;}
  }
  if(ok){count++; if(shape=="native") {for(int x:a)cout<<x;cout<<' ';for(int x:b)cout<<x;cout<<' ';for(int x:c)cout<<x;cout<<'\n';}}
 }
 cerr<<count<<'\n';
}
