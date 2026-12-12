// Independent verification: linked tags supplied, construct only rotated plaintexts.
#include <vector>
#include <array>
#include <cassert>
#include <iostream>
#include <algorithm>
#include <numeric>
using namespace std;
using I=long long;
constexpr int K=29, P=K*K*K, M=2*K*32;
int lm[2][P*K],bad,ranked[83][83];
struct Row{
    vector<int> w;
    vector<vector<int>> paths;
    Row(){
        int n;cin>>n;
        w.resize(n);
        for(int& x:w) cin>>x;
        paths.assign(32,vector<int>(n-1));
        for(auto& path:paths) for(int& x:path) cin>>x;
    }
};
int unclock(int x,int y,int t){
    return (ranked[x][y]+82*(2*t)-17*t)%82;
}
void score(const vector<int>& text,I* dst){
    I totals[2]={};
    for(int j=int(text.size())-4;j>=0;--j){
        int q=0;
        for(int i=j;i<j+4;i++){
            if(text[i]>=K){ q=-1;break; }
            q=q*K+text[i];
        }
        for(int l=0;l<2;l++) totals[l]+=q<0?bad:lm[l][q];
    }
    for(int h=0;h<K;h++){
        int q=h;
        for(int j=0;j<3;j++){
            if(text[j]>=K){ q=-1;break; }
            q=q*K+text[j];
        }
        for(int l=0;l<2;l++) *dst++=totals[l]+(q<0?bad:lm[l][q]);
    }
}
int main(){
    cin>>bad;
    for(auto& lang:lm) for(int& x:lang) cin>>x;
    for(auto& row:ranked) for(int& x:row) cin>>x;
    for(int c=0;c<4;c++){
        int refstep,lang,head;
        cin>>refstep>>lang>>head;
        int ref=((refstep-1)*K+head)*2+lang;
        array<array<I,M>,6> dp{};
        int count=0;
        for(int b=0;b<9;b++){
            Row row;
            auto& w=row.w;
            int n=int(w.size())-1;
            array<I,M> base{},best;
            best.fill(-1000000000000LL);
            vector<vector<int>> texts(32,vector<int>(n));
            for(int s=0;s<32;s++){
                for(int t=1;t<=n;t++) texts[s][row.paths[s][t-1]]=unclock(w[t-1],w[t],t);
                score(texts[s],&base[2*K*s]);
            }
            vector<vector<int>> survivors(32,vector<int>(n));
            for(auto& live:survivors) iota(live.begin(),live.end(),0);
            for(int t=1;t<=n;t++){
                for(int s=0;s<32;s++){
                    auto& live=survivors[s];
                    live.erase(find(live.begin(),live.end(),row.paths[s][t-1]));
                }
                for(int z=82;z>=0;z--){
                    if(z==w[t]||z==w[t-1]||(t<n&&z==w[t+1])) continue;
                    count++;
                    array<I,M> vals;
                    for(int s=0;s<32;s++){
                        auto& live=survivors[s];
                        auto& path=row.paths[s];
                        auto& old=texts[s];
                        auto p=old;
                        p[path[t-1]]=unclock(w[t-1],z,t);
                        if(t<n){
                            int m=n-t,d=((z-w[t])%m+m)%m;
                            for(int r=0;r<m;r++) p[live[(r+d)%m]]=old[live[r]];
                            int a=lower_bound(live.begin(),live.end(),path[t])-live.begin();
                            p[live[(a+d)%m]]=unclock(z,w[t+1],t+1);
                        }
                        score(p,&vals[2*K*s]);
                    }
                    for(int i=0;i<M;i++) best[i]=max(best[i],vals[i]-vals[ref]);
                }
            }
            for(int j=5;j>=0;j--)
                for(int i=0;i<M;i++){
                    dp[j][i]+=base[i]-base[ref];
                    if(j) dp[j][i]=max(dp[j][i],dp[j-1][i]+best[i]);
                }
        }
        cout<<count;
        for(auto& r:dp){
            I v=-1000000000000LL;
            for(int i=0;i<M;i++) if(i/(2*K)+1!=refstep) v=max(v,r[i]);
            cout<<" "<<v;
        }
        cout<<"\n"<<flush;
    }
    assert(cin);
}
