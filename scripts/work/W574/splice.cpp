// Per-panel upper bounds. The table stores integer log probabilities.
#include <iostream>
#include <array>
#include <vector>
#include <map>
#include <algorithm>
#include <cassert>
using namespace std;
using Key = array<int,4>;
constexpr int bad=-20723266;
constexpr int lengths[]={98,102,117,101,136,123,118,119,113};
struct LM {
    int size;
    vector<int> t;
    void read(){
        cin>>size;
        t.resize(size*size*size*size);
        for(auto& q:t)cin>>q;
    }
    int score(int x,int y,int z,int w) const{
        if(max(max(x,y),max(z,w))>=size)return bad;
        return t[((x*size+y)*size+z)*size+w];
    }
};
int main(){
    LM lm[2];
    for(auto& x:lm)x.read();
    map<Key,Key> reps;
    for(int a=1;a<=8;a++)for(int b=1;b<=8;b++)
    for(int c=1;c<=8;c++)for(int d=1;d<=8;d++)if(a!=c||b!=d){
        Key m={1+c*(d-b),a-c+a*c*(d-b),b-d,1+a*(b-d)};
        for(int& v:m)v=(v+82000)%82;
        reps.emplace(m,Key{a,b,c,d});
    }
    cout<<reps.size()<<endl;
    int lang,n;
    while(cin>>lang>>n){
        vector<vector<int>> book(n); vector<vector<long long>> truth(n);
        for(int k=0;k<n;k++){
            int N;cin>>N;
            auto& x=book[k];x.resize(N);
            for(auto& v:x)cin>>v;
            // Each runo sum can exceed int32. Use 64-bit prefix sums.
            auto& t=truth[k];t.resize(N+1);
            for(int i=3;i<N;i++)
                t[i+1]=t[i]+lm[lang].score(x[i-3],x[i-2],x[i-1],x[i]);
        }
        for(const auto& [mat,key]:reps){
            for(int model=0;model<2;model++){
                array<long long,68> gains;
                gains.fill(-4000000000LL);
                array<int,68> runo{},offset{};
                for(int k=0;k<n;k++){
                    auto& x=book[k];auto& T=truth[k];int N=x.size();
                    vector<int> y(N);
                    vector<long long> cost(N+1);
                    for(int start:{0,1}){
                        for(int j=start;j+1<N;j+=2){
                            y[j]=(mat[0]*x[j]+mat[1]*x[j+1])%82;
                            y[j+1]=(mat[2]*x[j]+mat[3]*x[j+1])%82;
                        }
                        cost[start+3]=0;
                        for(int j=start+3;j<N;j++)
                            cost[j+1]=cost[j]+lm[model].score(y[j-3],y[j-2],y[j-1],y[j])
                                      -(T[j+1]-T[j]);
                        for(int pairs=2;pairs<=67;pairs++){
                            int len=2*pairs;
                            for(int i=start;i+len<=N;i+=2){
                                long long v=cost[i+len]-cost[i+3];
                                if(v>gains[pairs]){
                                    gains[pairs]=v;runo[pairs]=k;offset[pairs]=i;
                                }
                            }
                        }
                    }
                }
                for(auto v:key)cout<<v<<" ";
                cout<<model;
                for(int j=2;j<=67;j++)cout<<" "<<gains[j]<<" "<<runo[j]<<" "<<offset[j];
                cout<<"\n";
            }
        }
        cout<<flush;
    }
}
