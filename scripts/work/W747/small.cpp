// Reference enumeration: enumerate every ordered pair/triple, with all
// other ranks absent. Test by direct position lookups on merged occurrences.
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
#include <cassert>
#include <ctime>
using namespace std;
struct Visit {int panel,t,d;};
int main(){
    int n,s,mode,lines;
    while(cin>>n>>s>>mode>>lines){
        vector<Visit> lists[4][82];
        const long long p=2147483647;
        for(int i=0;i<lines;i++){
            int l;cin>>l;
            long long x=s;
            for(int t=0;t<l;t++){
                x=x*16807%p;
                int y;cin>>y;
                for(int m:{2,3}){
                    long long v=x*(m-mode);
                    int d=v/p+(mode&&2*(v%p)>p);
                    lists[m][y].push_back({i,t,d});
                }
            }
        }
        for(int m:{2,3}){
            int shared=0,local=0;
            for(int x=0;x<n;x++)for(int y=x+1;y<n;y++)
            for(int z=(m==2?n:y+1);z<n+(m==2);z++){
                const int labels[]={x,y,z};
                int at[3]={},pos[3]={},last=-1;
                // Mask of permutations giving a specific resulting label.
                int fits[3][3]={},ways=0;
                for(int i=0;i<m;i++)pos[i]=i;
                do{
                    for(int i=0;i<m;i++)fits[i][pos[i]]|=1<<ways;
                    ways++;
                }while(next_permutation(pos,pos+m));
                int all=(1<<ways)-1,one=all,u=0;
                while(one){
                    int j=-1;
                    Visit a{lines,0,0};
                    for(int i=0;i<m;i++){
                        auto &v=lists[m][labels[i]];
                        if(at[i]>=int(v.size()))continue;
                        auto b=v[at[i]];
                        if(b.panel<a.panel || (b.panel==a.panel&&b.t<a.t)){a=b;j=i;}
                    }
                    if(j==-1)break;
                    at[j]++;
                    if(a.panel!=last){one=(1<<ways)-1;u=0;last=a.panel;}
                    u=(u+a.d)%m;
                    all &= fits[u][j];one &= fits[u][j];
                }
                shared+=all!=0;local+=one!=0;
            }
            cout<<shared<<" "<<local<<" ";
        }
        cout<<clock()<<endl;
    }
}
