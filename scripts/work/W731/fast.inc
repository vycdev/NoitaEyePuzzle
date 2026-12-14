    // Enumerate the same next masks while testing constrained panels first.
    // Order is local to this parent. A panel must support the current digit,
    // so at least one successor exists; OR the low and high without a branch.
    inline Mask support2(const Image *u,M m)const{
        int lo=__builtin_ctz(m),hi=31-__builtin_clz(m);
        Mask z=u->options[lo];z.add(u->options[hi]);
        m=(m&(m-1))&~(1u<<hi);
        z.add(u->options[__builtin_ctz(m|(1u<<30))]);
        for(m&=m-1;m;m&=m-1)z.add(u->options[__builtin_ctz(m)]);
        return z;
    }
    struct Plan {
        const Image *a,*b;
        uint8_t idx[8],panel;
        M rest;
    };
    bool hot(int t,const M *states,Mask mask,Test &r)const{
        M child[9];
        Plan plans[9];
        int order[9],n=0;
        for(int b=0;b<m;b++){
            M q=states[b];
            int cnt=__builtin_popcount(q);
            int i=n++;
            while(i && order[i-1]>cnt) {order[i]=order[i-1];plans[i]=plans[i-1];i--;}
            order[i]=cnt;
            auto &u=plans[i];
            u.a=at[t][b];u.b=at[t+1][b];u.panel=b;
            u.idx[0]=__builtin_ctz(q);
            u.idx[1]=31-__builtin_clz(q);
            q=(q&(q-1))&~(1u<<u.idx[1]);
            for(int j=2;j<8;j++){
                u.idx[j]=__builtin_ctz(q|(1u<<30));
                q&=q-1;
            }
            u.rest=q;
        }
        for(int w=0;w<3;w++)for(uint64_t j=mask.v[w];j;j&=j-1){
            if(r.edges==CAP){r.cap=true;return false;}
            r.edges++;
            r.depth=max(r.depth,t+1);
            int k=64*w+__builtin_ctzll(j);
            Mask allow{~0ull,~0ull,~0ull};
            auto apply=[&](int b) __attribute__((always_inline)) {
                auto &u=plans[b];
                auto &row=u.a->image[k];
                auto &p=u.idx;
                M z=(row[p[0]]|row[p[1]])|(row[p[2]]|row[p[3]])|(row[p[4]]|row[p[5]])|(row[p[6]]|row[p[7]]);
                for(M q=u.rest;q;q&=q-1)z|=row[__builtin_ctz(q)];

                child[u.panel]=z;
                allow.meet(support2(u.b,z));
            };
            apply(0);apply(1);apply(2);apply(3);
            if(allow.empty())continue;
            apply(4);apply(5);apply(6);
            if(allow.empty())continue;
            apply(7);apply(8);
            if(!allow.empty() && visit(t+1,child,allow,r))return true;
            if(r.cap)return false;
        }
        return false;
    }
