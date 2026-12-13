#include <iostream>
#include <string>
#include <vector>
#include <ctime>
using namespace std;
int f[64][136][82],g[64][136][82];
long long hist[3][136];
#include "schedule.h"
int main(){
    auto start=clock();
    vector<string> rows;
    string s;
    while(getline(cin,s)) rows.push_back(s);
    for(int k=0;k<64;++k) for(int t=1;t<=135;++t)
        for(int x=0;x<82;++x) {
            int a=k/8+1,b=k%8+1,u=(x/2+a*(1+x%2)+t)%41;
            int v=x%2^((b*u+t)%41%2),z=2*((u+b*v+a)%41)+v;
            f[k][t][x]=z; g[k][t][z]=x;
        }
    for(int p=0;p<64;++p) for(int q=0;q<64;++q) if(p!=q){
        unsigned char mask[136][29];
        for(int t=1;t<=135;++t) for(int x=0;x<29;++x){
            int y=g[q][t][f[p][t][x]];
            mask[t][x]=(x==y)+2*(y<26)+4*(y<29);
        }
        Scheduler plan[3][29];
        int offset=0;
        for(const auto &row:rows) {
          for(int i=0;i+98<=row.size();++i){
            int last[3]={};
            int flags=7;
            for(int t=1;t<=135 && t+i<row.size();++t){
                flags&=mask[t][row[i+t]-65];
                if(!flags) break;
                if(t>=97){
                    if(flags&1)last[0]=t;
                    if(flags&2)last[1]=t;
                    last[2]=t;
                }
                hist[0][t]+=flags&1; hist[1][t]+=(flags>>1)&1; hist[2][t]+=1;
            }
          if(last[2]){
            Mask seen=Mask(1)<<66;
            int y=66;
            for(int t=1;t<=last[2];++t){
                int z=(f[p][t][row[i+t]-65]+17*t)%82;
                y=z+(z>=y);
                seen|=Mask(1)<<y;
                if(t>=97) for(int j=0;j<9;j++) if(t+1==L[j])
                  for(int k=0;k<3;k++) if(last[k]>=t)
                    plan[k][row[i]-65].starts[j].push_back({i+offset,seen});
            }
          }
        }
        offset+=row.size();
        }
        for(int k=0;k<3;k++) for(int h=0;h<29;h++){
            auto &a=plan[k][h];
            if(a.starts[4].empty()) continue;
            int result=a.solve();
            cout<<"P "<<k<<" "<<p<<" "<<q<<" "<<h<<" "<<result<<" "<<a.nodes;
            if(result==3)for(int i:a.used)cout<<" "<<i;
            cout<<"\n";
        }
    }
    for(auto &counts:hist){for(auto x:counts) cout<<x<<" "; cout<<"\n";}
    cout<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
}
