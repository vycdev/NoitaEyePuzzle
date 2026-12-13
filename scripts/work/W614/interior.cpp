// Longest ambiguous unclocked intervals. No shared head or support constraint.
#include <iostream>
#include <vector>
#include <algorithm>
#include <cassert>
#include <ctime>
using namespace std;
struct Metric{
    long long n[3]={};
    int best=-1,w[4]={};
    void add(int v,int a,int b,int r,int s){
        n[0]+=v>=25;n[1]+=v>=34;n[2]+=v>=97;
        if(v>best){best=v;w[0]=a;w[1]=b;w[2]=r;w[3]=s;}
    }
    void dump(){
        cout<<best<<" ";
        for(auto x:n)cout<<x<<" ";
        for(auto x:w)cout<<x<<" ";
        cout<<'\n';
    }
};
int enc[64][29][29],inv[64][29][82];
struct Edge {int p,y;};
vector<Edge> edges[64][82];
int main(){
    vector<int> m;
    for(int u=1;u<82;u+=2)if(u!=41)m.push_back(u);
    for(int a=0;a<64;a++)for(int p=0;p<29;p++){
        fill(inv[a][p],inv[a][p]+82,-1);
        for(int x=0;x<29;x++){
            int z=x*m[((a/8+1)*p+a%8)%40]%82;
            inv[a][p][z]=x;
            edges[a][z].push_back({p,x});
            enc[a][p][x]=z;
        }
    }
    for(int lang=0;lang<2;lang++){
        vector<int> lines[26];
        for(int r=17;r<=25;r++){
            int n;cin>>n;lines[r].resize(n);
            for(auto&v:lines[r])cin>>v;
        }
        Metric backward[4],forward[4];
        long long hist[2][98]={};
        for(int a=0;a<64;a++)for(int b=0;b<64;b++)if(a!=b){
            unsigned allowed[29]={};
            for(int x=0;x<29;x++)for(int p=0;p<29;p++)
                for(auto e:edges[b][enc[a][p][x]])allowed[x]|=1u<<e.y;
            for(int r=17;r<=25;r++){
                auto& row=lines[r];int n=row.size();
                int after[29]={},known=0;
                for(int s=n-1;s>=0;s--){
                    int x=row[s],z=enc[a][s?row[s-1]:0][x];
                    int reset=inv[b][0][enc[a][0][x]];
                    int v=reset<0?0:1+after[reset];
                    int same=reset==x?known+1:0;
                    if(s && s+97<=n){hist[0][min(97,same)]++;hist[1][min(97,v)]++;}
                    int interior=0;
                    for(unsigned mask=allowed[x];mask;mask&=mask-1)
                        interior=max(interior,1+after[__builtin_ctz(mask)]);
                    backward[0].add(v,a,b,r,s);
                    backward[1].add(allowed[x]&(1u<<x)?known+1:0,a,b,r,s);
                    backward[2].add(interior,a,b,r,s);
                    backward[3].add(1+*max_element(after,after+29),a,b,r,s);
                    known=enc[b][s?row[s-1]:0][x]==z?known+1:0;
                    int tmp[29]={};
                    for(auto e:edges[b][z])tmp[e.p]=1+after[e.y];
                    copy(tmp,tmp+29,after);
                }
                // Independent forward propagation of earliest feasible starting offsets.
                // Reset recognition is not suffix-closed. Start each path at p=q=0.
                for(int s=0;s<n;s++){
                    int q=0,t=s;
                    for(;t<n;t++){
                        q=inv[b][q][enc[a][t==s?0:row[t-1]][row[t]]];
                        if(q<0)break;
                    }
                    forward[0].add(t-s,a,b,r,s);
                }
                int live[29][3]={};known=0;
                for(int t=0;t<n;t++){
                    int x=row[t],z=enc[a][t?row[t-1]:0][x];
                    int next[29][3]={},longest[3]={};
                    for(int y=0;y<29;y++){

                        next[y][1]=(allowed[x]>>y)&1;
                        next[y][2]=1;
                    }
                    if(t)for(int p=0;p<29;p++){
                        int y=inv[b][p][z];if(y<0)continue;
                        for(int j=1;j<3;j++)if(live[p][j])
                            next[y][j]=max(next[y][j],live[p][j]+1);
                    }
                    for(int y=0;y<29;y++)for(int j=1;j<3;j++){
                        live[y][j]=next[y][j];longest[j]=max(longest[j],next[y][j]);
                    }
                    int one=(allowed[x]>>x)&1;
                    known=(known && enc[b][row[t-1]][x]==z)?known+1:one;
                    forward[1].add(known,a,b,r,t-known+1);
                    for(int j=1;j<3;j++)forward[j?j+1:0].add(longest[j],a,b,r,t-longest[j]+1);
                }
            }
        }
        for(int j=0;j<4;j++){
            backward[j].dump();
            assert(backward[j].best==forward[j].best);
            for(int k=0;k<3;k++)if(backward[j].n[k]!=forward[j].n[k]){cerr<<j<<" "<<k<<" "<<backward[j].n[k]<<" "<<forward[j].n[k]<<"\n";return 1;}
        }
        for(auto& h:hist){for(auto x:h)cout<<x<<" ";cout<<'\n';}
        cout.flush();
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
