// Practice only. Necessary conditions on same-size peers at a fixed word.
// Route 0 intersects incoming and outgoing lists once, then shrinks the
// sites. Route 1 propagates the losses immediately across reflected gaps.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <vector>
using namespace std;
using U = unsigned __int128;
using I = uint64_t;
const I P=2147483647;
struct Gap {U mask; int quota;};
struct Visit {int y; I state;};
U bit(int j){return U(1)<<j;}
int number(U v){return __builtin_popcountll(I(v))+__builtin_popcountll(I(v>>64));}
int pop(U& v){
    int i=I(v)?__builtin_ctzll(I(v)):64+__builtin_ctzll(I(v>>64));
    v^=bit(i);
    return i;
}

int main(int argc,char** argv){
    assert(argc==2);
    bool reverse=stoi(argv[1]);
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n,G,panels,L,words;
    I stop;
    char sampler;
    while(cin>>n>>G>>sampler>>stop>>panels>>L>>words){
        assert(G>=1 && G<=n && n<=82);
        vector<vector<int>> data(panels);
        for(auto& row:data){
            int k;cin>>k;
            row.resize(k);
            for(auto& y:row)cin>>y;
        }
        // Physical masks for the reflected route.
        U arc[82][82]{};
        for(int e=0;e<n;e++)for(int k=1;k<n;k++)
            arc[e][k]=arc[e][k-1]|bit((e+k)%n);
        for(int word=0;word<words;word++){
            if(double(clock())/CLOCKS_PER_SEC>=90)return 2;
            vector<int> w(L);
            for(auto& x:w)cin>>x;
            vector<Visit> visits[82];
            for(auto& row:data){
                int b=0;
                I s=stop;
                for(int t=0;t<int(row.size());t++){
                    s=s*16807%P;
                    b=(b+row[t]+w[t%L])%n;
                    visits[b].push_back(reverse?Visit{n-1-row[t],P-s}:Visit{row[t],s});
                }
            }
            for(int e=0;e<n;e++)sort(visits[e].begin(),visits[e].end(),
                [](Visit a,Visit b){return a.y<b.y;});
            U sizes[82];
            fill_n(sizes,n,U(1));
            vector<Gap> needs[82];
            for(int m=2;m<=n-G+1;m++){
                U sites=0,adj[82]{};
                for(int e=0;e<n;e++){
                    needs[e].clear();
                    int y=0,q=0;
                    bool feasible=true;
                    for(int i=0;i<=int(visits[e].size());i++){
                        int end=n-1,want=m-1;
                        if(i<int(visits[e].size())){
                            auto v=visits[e][i];
                            end=v.y;
                            if(sampler=='F')want=m*v.state/P;
                            else if(reverse)want=(2*(m-1)*v.state+P)/(2*P);
                            else want=((m-1)*v.state+P/2)/P;
                        }
                        if(want<q || want-q>end-y){feasible=false;break;}
                        if(want>q){
                            U mask=0;
                            if(reverse)mask=arc[e][end]^arc[e][y];
                            else for(int j=y+1;j<=end;j++)mask|=bit((e+n-j)%n);
                            needs[e].push_back({mask,want-q});
                            adj[e]|=mask;
                        }
                        y=end;q=want;
                    }
                    if(feasible)sites|=bit(e);
                    else adj[e]=0;
                }
                if(reverse){
                    // A disappearing member can affect only its neighbours.
                    U todo=sites;
                    while(todo && number(sites)>=m){
                        int e=pop(todo);
                        U support=0;
                        for(U js=sites&adj[e];js;){
                            int j=pop(js);
                            if(adj[j]&bit(e))support|=bit(j);
                        }
                        for(auto g:needs[e])if(number(g.mask&support)<g.quota){
                            sites^=bit(e);
                            todo|=support;
                            break;
                        }
                    }
                }else{
                    U incoming[82]{};
                    for(U es=sites;es;){
                        int e=pop(es);
                        for(U js=adj[e]&sites;js;)incoming[pop(js)]|=bit(e);
                    }
                    while(number(sites)>=m){
                        U before=sites;
                        for(U es=before;es;){
                            int e=pop(es);
                            for(auto g:needs[e])if(number(g.mask&before&incoming[e])<g.quota){
                                sites^=bit(e);break;
                            }
                        }
                        if(sites==before)break;
                    }
                }
                if(number(sites)>=m)while(sites)sizes[pop(sites)]|=bit(m-1);
            }
            for(int e=0;e<n;e++)cout<<I(sizes[e])<<' '<<I(sizes[e]>>64)<<' ';
            cout<<'\n';
        }
    }
    cout<<"cpu "<<double(clock())/CLOCKS_PER_SEC<<'\n';
}
