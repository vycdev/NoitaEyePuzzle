#pragma once
#include "pairing.hpp"
// Neither bank names nor letter assignments are needed. Minimize
// required preflag types separately for each putative pair of members.
struct Bound {
    M step[83]={},all;
    int score[83][83],maxL;
    Pairing &f;
    vector<M> anchors;
    Bound(const vector<V> &rows,Pairing &pair,int dir,int limit=29):maxL(limit),f(pair){
        all=f.all;
        for(auto &t:rows)for(int j=1;j<int(t.size());j++)step[t[j-dir]]|=bit(t[j-1+dir]);
        for(int i=0;i<83;i++){
            fill_n(score[i],83,84);
            if(!(all&bit(i)))continue;
            anchors.push_back(bit(i));
            if(dir)for(M m=f.g[i]&(bit(i)-1);m;m&=m-1)anchors.push_back(bit(i)|bit(pick(m)));
        }
        for(M a:anchors){
            M C[83]={};
            for(M q=all;q;q&=q-1){
                int i=pick(q);
                C[i]=bit(i)|((bit(i)&a)?0:step[i]);
            }
            // Transitive closure after deleting outgoing arcs of stops.
            for(M q=all^a;q;q&=q-1){
                int k=pick(q);
                for(M t=all;t;t&=t-1){
                    int j=pick(t);
                    if(C[j]&bit(k))C[j]|=C[k];
                }
            }
            M ok=0;
            for(M q=all;q;q&=q-1){
                int i=pick(q);
                C[i]|=a;
                M seen=a,todo=bit(i)&~a;
                while(todo){
                    int u=pick(todo);seen|=bit(u);todo=(todo|step[u])&~seen;
                }
                assert(C[i]==seen);
                if(sizeOf(C[i])-f.total<=maxL)ok|=bit(i);
            }
            for(M q=ok;q;q&=q-1){
                int i=pick(q);
                for(M r=q&(q-1);r;r&=r-1){
                    int j=pick(r);
                    M m=C[i]|C[j];int n=sizeOf(m);
                    if(n-f.total>maxL || score[i][j]<=max(1,n-f.total))continue;
                    int saved=sizeOf(a)==2?1+f.checked(m^a):f.checked(m);
                    score[i][j]=score[j][i]=min(score[i][j],n-saved);
                }
            }
        }
    }
    M lower(int L)const{
        M incompatible[83]={},best=0;
        for(M q=all;q;q&=q-1){
            int i=pick(q);
            for(M r=q&(q-1);r;r&=r-1){
                int j=pick(r);
                if(score[i][j]>L){incompatible[i]|=bit(j);incompatible[j]|=bit(i);}
            }
        }
        for(M q=all;q;q&=q-1){
            int i=pick(q);
            M selected=bit(i),p=incompatible[i];
            while(p){
                int maxd=-1,v=-1;
                for(M r=p;r;r&=r-1){
                    int j=pick(r),d=sizeOf(p&incompatible[j]);
                    if(d>maxd){v=j;maxd=d;}
                }
                selected|=bit(v);p&=incompatible[v];
            }
            if(sizeOf(selected)>sizeOf(best))best=selected;
        }
        for(M q=best;q;q&=q-1){
            int i=pick(q);
            for(M r=q&(q-1);r;r&=r-1)assert(score[i][pick(r)]>L);
        }
        return best;
    }
};
void tests(){
    mt19937 gen(63906);
    for(int rep=0;rep<160;rep++){
        int dir=rep%2,L=2+gen()%7;
        map<int,int> chart;
        vector<V> rows;
        for(int z=0;z<1+rep%3;z++){
            V y;int last=-1,phase=0;
            for(int j=0;j<20;j++){
                V w(1+gen()%8);for(int &x:w)x=gen()%L;
                for(int c:w){
                    int token=c+L*(dir?w.back():w.front());
                    phase=last==token?1-phase:0;last=token;
                    int rank=chart.emplace(token*2+phase,chart.size()).first->second;
                    y.push_back(rank);
                }
            }
            rows.emplace_back(y.begin()+gen()%5,y.end()-gen()%5);
        }
        assert(chart.size()<=83);
        Pairing f(rows);Bound b(rows,f,dir,L);
        for(auto x:chart)for(auto y:chart)if(x.second!=y.second && x.first/(2*L)==y.first/(2*L) &&
            (f.all&bit(x.second)) && (f.all&bit(y.second)))assert(b.score[x.second][y.second]<=L);
        assert(sizeOf(b.lower(L))<=L);
    }
    for(int r=0;r<200;r++){
        int n=2+gen()%7,dir=r%2;
        vector<V> rows(1);
        for(int i=0;i<n;i++)rows[0].push_back(i);
        for(int j=0;j<12;j++){int x=gen()%n;if(rows[0].back()!=x)rows[0].push_back(x);}
        Pairing f(rows);Bound b(rows,f,dir,n);
        // Every possible single bank, independent of all remaining ranks.
        int v[8][8];for(auto &z:v)fill_n(z,8,84);
        for(int m=1;m<(1<<n);m++)for(M a:b.anchors)if((a&m)==a){
            bool ok=true;
            auto &y=rows[0];
            for(int i=1;i<int(y.size());i++)
                if((bit(y[i-dir])&(M(m)^a)) && !(bit(y[i-1+dir])&m))ok=false;
            if(!ok)continue;
            int L=sizeOf(m)-(sizeOf(a)==2?1+f.leaves(m^a):f.leaves(m));
            for(int i=0;i<n;i++)for(int j=0;j<i;j++)if((m>>i&1)&&(m>>j&1))v[i][j]=min(v[i][j],L);
        }
        for(int i=0;i<n;i++)for(int j=0;j<i;j++)assert(v[i][j]==b.score[i][j]);
    }
}
