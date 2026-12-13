#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

using Bits=__uint128_t;
using Table=array<Bits,83>;
using Panel=vector<int>;
using Edges=vector<pair<int,int>>;
using Schedule=array<Edges,4>;
int countbits(Bits b){return __builtin_popcountll(b)+__builtin_popcountll(b>>64);}
int first(Bits b){
    auto low=(unsigned long long)b;
    if(low)return __builtin_ctzll(low);
    return 64+__builtin_ctzll(b>>64);
}

struct PairGraph {
    Table group{},links{};
    bool apply(const Edges& arcs,int width){
        for(auto [u,v]:arcs){
            Bits bit=Bits(1)<<v;
            if(group[u]&bit)continue;
            group[u]|=bit;
            for(Bits m=group[u];m;m&=m-1){
                int y=first(m);
                links[y]|=group[u];
                if(countbits(links[y])>width)return false;
            }
        }
        return true;
    }
};
struct Incidence {
    Table in{},out{};
    bool apply(const Edges& arcs,int width){
        for(auto [u,v]:arcs){
            in[v]|=Bits(1)<<u;
            out[u]|=Bits(1)<<v;
        }
        for(Bits parents:in){
            Bits all=0;
            while(parents){
                all|=out[first(parents)];
                parents&=parents-1;
            }
            if(countbits(all)>width)return false;
        }
        return true;
    }
};

template<class State>
int walk(const vector<Schedule>& panels,int i,State s,int width,vector<int>& pruned){
    if(i==(int)panels.size())return 1;
    int live=0;
    for(auto& arcs:panels[i]){
        State next=s;
        if(next.apply(arcs,width))live+=walk(panels,i+1,next,width,pruned);
        else pruned[i]++;
    }
    return live;
}

int main(){
    int n,trim,width;
    string d;
    while(cin>>n>>trim>>width>>d){
        vector<Schedule> panels(n),independent(n);
        PairGraph positive;
        Incidence control;
        for(int i=0;i<n;i++){
            int length,truth;
            cin>>length>>truth;
            Panel p(length);
            for(auto& x:p)cin>>x;
            for(int r=0;r<4;r++){
                for(int t=trim;t<length;t++){
                    int u=t-8+d[(t+r)%4]-'0';
                    if(u>=trim)panels[i][r].push_back({p[u],p[t]});
                }
                Panel q(7,-1);
                for(int t=0;t<length;t++){
                    int v=q[d[(r+t)%4]-'1'];
                    if(v>=trim)independent[n-1-i][r].push_back({p[v],p[t]});
                    q.erase(q.begin());q.push_back(t);
                }
                assert(panels[i][r]==independent[n-1-i][r]);
            }
            if(truth>=0){
                assert(positive.apply(panels[i][truth],width));
                assert(control.apply(independent[n-1-i][truth],width));
            }
        }
        vector<int> a(n),b(n);
        int x=walk(panels,0,PairGraph(),width,a);
        int y=walk(independent,0,Incidence(),width,b);
        assert(x==y);
        if(n<=5){
            int live=0;
            for(int t=0;t<(1<<(2*n));t++){
                Edges all;
                for(int i=0;i<n;i++){
                    auto& part=panels[i][(t>>(2*i))&3];
                    all.insert(all.end(),part.begin(),part.end());
                }
                live+=Incidence().apply(all,width);
            }
            assert(live==x);
        }
        cout<<x;
        for(auto row:{a,b}){
            int total=x;
            for(int i=0;i<n;i++){
                total+=row[i]<<(2*(n-1-i));
                cout<<" "<<row[i];
            }
            assert(total==(1<<(2*n)));
        }
        cout<<endl;
    }
}
