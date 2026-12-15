// Extra check of the only inconclusive bank lower bound on comparisons.
#include "reach.cpp"
extern "C" int condition(const unsigned char*b,const unsigned char*s,const unsigned char*q,
                         const unsigned char*w,int f,int*out){
    Input p(N,9,f,b,s,w);
    int which=-1;
    for(int a=0;a<N;a++) for(int c=0;c<N;c++){
        int counts[6];
        p.run(Law(N,s,q,a,c),counts);
        if(counts[3]<38){
            assert(counts[3]==36 && which<0);
            which=N*a+c;
        }
    }
    assert(which>=0);
    Law law(N,s,q,which/N,which%N);
    for(int k=1;k<=6;k++){
        Mask groups[9][2][143]{};
        for(int h=0;h<9;h++) for(int pattern=0;pattern<(1<<k);pattern++){
            Deck live{},loc=p.where;
            copy(b,b+N,live.begin());
            auto row=p.rows[h];
            auto &group=groups[h][pattern&1];
            for(int t=0;t<k;t++){
                int r=loc[row[t]];
                assert(live[r]==row[t]);
                group[t]|=bit(r);
                auto before=live;
                for(int j=0;j<N;j++) live[j]=before[s[j]];
                int x=law.x[r],y=law.y[r];
                if(pattern>>t&1) swap(live[x],live[y]);
                for(int g=0;g<N;g++){
                    int z=law.inv[loc[g]];
                    if((pattern>>t&1) && (z==x || z==y)) z^=x^y;
                    loc[g]=z;
                    assert(live[z]==g);
                }
            }
            CardSets state{};
            for(int j=0;j<N;j++) state[j]=bit(live[j]);
            Mask history[143];
            for(int t=k;t<p.sizes[h];t++){
                Mask slots=law.update(row[t],state,p.power[t-k],p.power[t-k+1]);
                assert(slots==law.path(loc[row[t]],t-k,row+k,history));
                group[t]|=slots;
                history[t-k]=slots;
            }
        }
        int remaining=0;
        for(int code=0;code<512;code++){
            Mask fixed=0;
            vector<Mask> other;
            int best=0;
            for(int t=0;t<p.end && best<38;t++){
                for(int h=0;h<9;h++) if(t<p.sizes[h]){
                    Mask u=groups[h][code>>h&1][t];
                    assert(u);
                    if(!(u&(u-1))) fixed|=u;
                    else other.push_back(u);
                }
                best=max(best,pack(fixed,other));
            }
            remaining+=best<38;
            out[(k-1)*512+code]=best;
        }
        if(!remaining) return 10000*k+which;
    }
    return 70000+which;
}
