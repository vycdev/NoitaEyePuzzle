#include <algorithm>
#include <chrono>
#include <iostream>
using namespace std;
int pt[9][48], ct[9][48], len;
int main(int argc,char**argv){
 int cap=stoi(argv[1]); cin>>len; for(int b=0;b<9;b++)for(int i=0;i<len;i++)cin>>pt[b][i]; for(int b=0;b<9;b++)for(int i=0;i<len;i++)cin>>ct[b][i];
 auto start=chrono::steady_clock::now(); long long tried=0, checks=0;
 for(int p0=0;p0<7;p0++)for(int p1=0;p1<7;p1++)if(p1!=p0)for(int p2=0;p2<7;p2++)if(p2!=p0&&p2!=p1)
 for(int s0=1;s0<7;s0++)for(int s1=1;s1<7;s1++)for(int s2=1;s2<7;s2++)for(int h0=0;h0<7;h0++){
  if(++tried%1024==0 && chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap){cout<<"UNKNOWN "<<tried<<" "<<checks<<endl;return 0;}
  int pitch[3]={p0,p1,p2},step[3]={s0,s1,s2},map[7],inv[7];fill(map,map+7,-1);fill(inv,inv+7,-1);bool ok=true;
  for(int b=0;b<9&&ok;b++){int p[2]={p0,p1},age[2]={0,1},amp[2]={1,1},h=h0,prev=-1;
   for(int t=0;t<len;t++){int e[7],ord[7];for(int x=0;x<7;x++){ord[x]=x;e[x]=0;for(int j=0;j<2;j++){int d=min((x-p[j]+7)%7,(p[j]-x+7)%7);e[x]+=(amp[j]+1)*(3-d);}}
    sort(ord,ord+7,[&](int x,int y){return e[x]!=e[y]?e[x]>e[y]:x<y;});
    int a=pt[b][t],y=ct[b][t],k=0,coord=-1;
    for(int j=0;j<7;j++){int z=(ord[j]+h)%7;if(prev>=0&&z==inv[prev])continue;if(k++==a){coord=z;break;}}
    checks++;if((map[coord]!=-1&&map[coord]!=y)||(inv[y]!=-1&&inv[y]!=coord)){ok=false;break;}
    map[coord]=y;inv[y]=coord;age[0]++;age[1]++;int v=a==2?(age[1]>age[0]?1:0):t%2;p[v]=pitch[a];age[v]=0;amp[v]=a==2?0:1+a;h=(h+step[a])%7;prev=y;
   }
  }
  if(ok){for(int i=0;i<7;i++)if(map[i]<0)for(int j=0;j<7;j++)if(inv[j]<0){map[i]=j;inv[j]=i;break;}
   cout<<"SAT "<<tried<<" "<<checks<<" "<<p0<<" "<<p1<<" "<<p2<<" "<<s0<<" "<<s1<<" "<<s2<<" "<<h0;for(int x:map)cout<<" "<<x;cout<<endl;return 0;}
 }
 cout<<"UNSAT "<<tried<<" "<<checks<<endl;
}
