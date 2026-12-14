#define W696_SPLICE
#define W696_JOINT
#include "three.cpp"

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int m,n,L,packets;
    while(cin>>m>>n>>L>>packets) {
        Lexicon x(unpack(),L);
        for(int i=0;i<packets;++i) {
            Table b{};
            b.m=m; b.n=n;
            int mode;
            cin>>mode>>b.safe>>b.M;
            read(b.deck,m);
            read(b.site,n);
            read(b.Q,m);
            for(int h=0;h<b.M;++h) read(b.action[h],m);
            b.init();
            string a=unpack(),wantA=unpack(),c=unpack(),wantC=unpack();
            assert(mode==3 || mode==4);
            bool anchor4=(mode==4);
            if(anchor4) {
                swap(a,c);
                swap(wantA,wantC);
            }
            assert(a.size()<=size_t(L) && c.size()<=size_t(L));
            int first=anchor4?2:3;
            Front f(x,b,a,first);
            Back z(x,b,a,first);
            assert(f.best==z.best && f.hits==z.hits);
            bool planted=U(wantA[0])!=90;
            if(planted) assert(f.hits.count(wantA));
            Count pairs=0,probes=0;
            int deepest=0;
            bool cap=false;
            array<Count,9> hist{};
            for(auto &[word,sol]:f.hits) {
                Front g(x,b,c,mode,&sol.binding);
                Back y(x,b,c,mode,&sol.binding);
                assert(g.hits==y.hits && g.best==y.best);
                deepest=max(deepest,g.best);
                if(planted && wantA==word) assert(g.hits.count(wantC));
                if(!g.hits.empty()) replay_hits({{word,sol}},b,x,a);
                for(auto &[w,o]:g.hits) {
                    if(probes==2000000){cap=true;break;}
                    ++probes;
                    assert(agree(sol,o,b.n));
                    replay_hits({{w,o}},b,x,c);
                    // The second binding includes the anchor's nonterminal
                    // constraints unchanged. Recheck both under this union.
                    Solution together=o;
                    together.cost=sol.cost;
                    replay_hits({{word,together}},b,x,a);
                    ++pairs;
                    ++hist.at(sol.cost+o.cost+2);
                }
                if(cap) break;
            }
            cout<<f.best<<' '<<f.hits.size()<<' '<<deepest<<' '<<probes<<' '<<pairs<<' '<<cap;
            for(int k=2;k<=8;++k) cout<<' '<<hist[k];
            cout<<'\n'<<flush;
        }
    }
}
