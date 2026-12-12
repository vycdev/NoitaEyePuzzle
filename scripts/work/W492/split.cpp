// Exhaustive seven-card split oracle. Follow glyphs as positions, inverse to
// tc1481_oracle's deck. Encode every legal reset by glyph order starting at 0.
#include <algorithm>
#include <array>
#include <bitset>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using P=array<int,7>;
using Set=bitset<720>;
vector<P> moves;
bool hybrid=false;
int rotated[176][7];
struct Signatures {
    array<bitset<49>,720> readers;
    array<bitset<176*176>,720> rows;
};
Signatures sig[2];
struct Search {
    vector<int> obs,fixed;
    int r[2];
    P act[2];
    Set found;
    int xindex,yindex,host;
    void finish(P slots) {
        // slots[g] now holds g's reset position. Complete unobserved slots.
        P deck; deck.fill(-1);
        vector<int> rest;
        for(int g=0;g<7;g++)
            if(slots[g]<0) rest.push_back(g);
            else deck[slots[g]]=g;
        do {
            int u=0;
            P d=deck;
            for(int &g:d) if(g<0) g=rest[u++];
            int origin=find(d.begin(),d.end(),0)-d.begin();
            rotate(d.begin(),d.begin()+origin,d.end());
            int code=0;
            for(int i=1;i<7;i++)
                code=code*(7-i)+count_if(d.begin()+i+1,d.end(),[&](int g){return g<d[i];});
            found.set(code);
            if(hybrid){
                sig[host].readers[code].set(((7-origin)%7)*7+(r[1]+7-origin)%7);
                sig[host].rows[code].set(rotated[xindex][origin]*176+rotated[yindex][origin]);
            }
        } while(next_permutation(rest.begin(),rest.end()));
    }
    void visit(int t,P positions,P slots) {
        if(t==int(obs.size())) {
            P reset=positions;
            for(int &s:reset) if(s>=0) s=slots[s];
            finish(reset);return;
        }
        int g=obs[t];
        for(int a=0;a<2;a++) {
            if(fixed[t]>=0 && fixed[t]!=a) continue;
            P next=positions,init=slots;
            if(positions[g]<0){
                if(find(positions.begin(),positions.end(),r[a])!=positions.end()) continue;
                // Transport the complete reset back from the final inferred
                // positions via the accumulated inverse action.
                next[g]=r[a];
            } else if(positions[g]!=r[a]) continue;
            for(int &s:next) if(s>=0) s=act[a][s];
            for(int i=0;i<7;i++) init[act[a][i]]=slots[i];
            visit(t+1,next,init);
        }
    }
    Set solve() {
        P empty; empty.fill(-1);
        P identity; iota(identity.begin(),identity.end(),0);
        r[0]=0;
        for(r[1]=1;r[1]<7;r[1]++) for(xindex=0;xindex<176;xindex++) for(yindex=0;yindex<176;yindex++){
            act[0]=moves[xindex];act[1]=moves[yindex];
            visit(0,empty,identity);
            if(!hybrid && found.all())return found;
        }
        return found;
    }
};
int main(int argc,char**){
    hybrid=argc>1;
    P p;iota(p.begin(),p.end(),0);
    do {
        int n=0;bool invol=true;
        for(int i=0;i<7;i++){n+=p[i]!=i;invol&=p[p[i]]==i;}
        if(!n||n==3||(n==4&&invol)){
            P a;
            for(int i=0;i<7;i++)a[i]=p[(i+1)%7];
            moves.push_back(a);
        }
    }while(next_permutation(p.begin(),p.end()));
    if(moves.size()!=176)return 1;
    for(int m=0;m<176;m++)for(int o=0;o<7;o++){
        P tmp;
        for(int i=0;i<7;i++)tmp[i]=(moves[m][(i+o)%7]+7-o)%7;
        rotated[m][o]=find(moves.begin(),moves.end(),tmp)-moves.begin();
        if(rotated[m][o]>=176)return 2;
    }
    int jobs;cin>>jobs;
    while(jobs--){
        int hosts;cin>>hosts;
        Set both;both.set();
        while(hosts--){
            if(hybrid){
                for(auto &v:sig[hosts].readers)v.reset();
                for(auto &v:sig[hosts].rows)v.reset();
            }
            int n;cin>>n;
            Search s;s.host=hosts;s.obs.resize(n);s.fixed.resize(n);
            for(auto &g:s.obs)cin>>g;
            for(auto &a:s.fixed)cin>>a;
            Set one=s.solve();
            cout<<one.count()<<' ';
            both&=one;
        }
        cout<<both.count();
        if(hybrid){
            int r=0,m=0;
            for(int i=0;i<720;i++){
                r+=(sig[0].readers[i]&sig[1].readers[i]).count();
                m+=(sig[0].rows[i]&sig[1].rows[i]).count();
            }
            cout<<' '<<r<<' '<<m;
        }
        cout<<'\n';
    }
}
