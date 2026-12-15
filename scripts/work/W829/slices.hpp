// Alternate traversal for the parity projection. Uses the same local tests.
// Put one turn's entire outgoing support consecutively in memory. Forward
// check it against every row before splitting. A singleton also gets a turn.
struct Dense {
    Problem& p;
    vector<Domain> support;
    int strength[83]{};
    int failed[83]{};
    explicit Dense(Problem& ref):p(ref),support(p.n*p.k){}
    template<class Row>
    bool solve(Domain& d,Row& adj,int* degree){
        for(int g=0;g<p.k;g++){
            strength[g]=10+degree[g];
            for(Bits b=d[g];b;b&=b-1){
                int a=ix(b);
                auto& v=support[g*p.n+a];
                v=d;v[g]=one(a);
                for(auto& e:adj[g])v[e.h]=e.ok[a];
            }
        }
        return search(d,one(p.k)-1,0);
    }
    bool search(const Domain& d,Bits todo,int level){
        p.enter(level);
        if(!todo)return p.done(d);
        int g=-1,best=1,w=0;
        for(Bits b=todo;b;b&=b-1){
            int i=ix(b),u=pop(d[i]),v=strength[i]+min(150,failed[i]/8);
            if(!u){failed[i]++;return p.fail(i,-1);}
            if(u*w<best*v || (u==1 && best>1)){
                if(best==1 && g!=-1 && u>1)continue;
                g=i;best=u;w=v;
            }
        }
#ifdef ORDERING
        int priority=0;
        for(Bits b=todo;b;b&=b-1){
            int h=ix(b),r=advice.first(h,d[h]);
            if(r>priority){g=h;priority=r;}
        }
#endif
        for(Bits b=d[g];b;){
            int a=ix(b);
#ifdef ORDERING
            for(Bits q=b;q;q&=q-1)if(advice.loss(g,ix(q))<advice.loss(g,a))a=ix(q);
#endif
            b^=one(a);
            auto& v=support[g*p.n+a];
            Domain next;
            for(int j=0;j<83;j++)next[j]=d[j]&v[j];
            if(search(next,todo^one(g),level+1))return true;
        }
        return false;
    }
};
