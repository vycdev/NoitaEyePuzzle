#include "base.hpp"
#include <random>
struct Classes{
    vector<V> byCount[136];
    V sizes;
    Classes(const int *x,int n){
        int id[2048];fill_n(id,2048,-1);
        vector<V> sets;
        for(int i=0;i<n;i++){
            int &v=id[x[i]];
            if(v<0){v=sets.size();sets.emplace_back();}
            sets[v].push_back(i);
        }
        for(auto &c:sets){
            if(byCount[c.size()].empty())sizes.push_back(c.size());
            byCount[c.size()].push_back(c);
        }
    }
};
using Lists=vector<V>;
struct Matching {
    int m;
    int cost[136][136],partner[136],hit[136],seen[136],stamp=0;
    Matching(const Lists &a,const Lists &b):m(a.size()){
        assert(a.size()==b.size());
        for(int i=0;i<m;i++)for(int j=0;j<m;j++){
            assert(a[i].size()==b[j].size());
            int highest=0;
            for(int t=0;t<int(a[i].size());t++)highest=max(highest,abs(a[i][t]-b[j][t]));
            cost[i][j]=highest;
        }
    }
    bool extend(int i,int d){
        if(seen[i]==stamp)return false;
        seen[i]=stamp;
        for(int j=0;j<m;j++)if(cost[i][j]<=d && hit[j]!=stamp){
            hit[j]=stamp;
            if(partner[j]<0 || extend(partner[j],d)){partner[j]=i;return true;}
        }
        return false;
    }
    bool feasible(int d){
        fill_n(partner,m,-1);fill_n(hit,m,0);fill_n(seen,m,0);
        for(int i=0;i<m;i++){
            ++stamp;
            if(extend(i,d))continue;
            // Direct Hall certificate: count every neighbor of the
            // visited left set independently of augmenting-path state.
            int used=0,neighbors=0;
            for(int j=0;j<m;j++){
                used+=seen[j]==stamp;
                bool adjacent=false;
                for(int k=0;k<m;k++)if(seen[k]==stamp && cost[k][j]<=d)adjacent=true;
                neighbors+=adjacent;
            }
            assert(neighbors<used);
            return false;
        }
        return true;
    }
};
int minimum(const Classes &a,const Classes &b,int n){
    V used(n),covered(n);int answer=0;
    // Singletons are already ordered by first occurrence.
    for(int k:a.sizes){
        auto &x=a.byCount[k],&y=b.byCount[k];
        assert(x.size()==y.size());
        Matching g(x,y);
        int lo=-1,hi=n-1;
        if(k==1){
            hi=0;
            for(int i=0;i<g.m;i++)hi=max(hi,g.cost[i][i]);
        }else while(lo+1<hi){
            int d=(lo+hi)/2;
            if(g.feasible(d))hi=d;else lo=d;
        }
        if(hi>0)assert(!g.feasible(hi-1));
        assert(g.feasible(hi));answer=max(answer,hi);
        for(int j=0;j<g.m;j++)for(int h=0;h<k;h++){
            int u=x[g.partner[j]][h],v=y[j][h];
            assert(abs(u-v)<=hi);used[u]++;covered[v]++;
        }
    }
    assert(used==V(n,1) && covered==used);
    return answer;
}
void tiny(){
    mt19937 gen(63912);
    for(int k=0;k<200;k++){
        int n=2+gen()%7;
        V a(n),order(n);iota(order.begin(),order.end(),0);
        for(int &x:a)x=gen()%5;
        V b=a;shuffle(b.begin(),b.end(),gen);
        int best=n;
        do{
            int high=0;bool ok=true;
            for(int i=0;i<n && ok;i++){
                high=max(high,abs(i-order[i]));
                for(int j=0;j<i;j++)if((a[i]==a[j])!=(b[order[i]]==b[order[j]]))ok=false;
            }
            if(ok)best=min(best,high);
        }while(next_permutation(order.begin(),order.end()));
        assert(minimum(Classes(a.data(),n),Classes(b.data(),n),n)==best);
    }
}
int main(){
    auto start=Clock::now();
    load();tiny();mt19937 gen(63912);
    ofstream out("results/work/W639/transposition.tsv");
    out<<"lang arm panel starts profiles minimum ties runo start\n";
    for(auto &book:books)for(int arm=0;arm<4;arm++){
        int cnt[9]={},hits[9]={},ties[9]={},best[9],r0[9]={},s0[9];
        fill_n(best,9,136);fill_n(s0,9,-1);
        for(int r=0;r<50;r++){
            Run u(book.runs[r]);auto t=u.tokens(u.edge(arm,book.vowel));
            for(auto &p:book.plants[arm])if(p.r==r){
                Classes a(t.data()+p.s,p.n);
                assert(minimum(a,Classes(p.y.data(),p.n),p.n)==0);
                V ord(p.n),y;int d=0;
                iota(ord.begin(),ord.end(),0);shuffle(ord.begin(),ord.end(),gen);
                for(int j:ord){d=max(d,abs(int(y.size())-j));y.push_back(p.y[j]);}
                assert(minimum(a,Classes(y.data(),p.n),p.n)<=d);
            }
            // Predecessors and successors give an independent count
            // by each class's first position within the window.
            V prev(t.size()),next(t.size()),last(2048,-1);
            for(int j=0;j<int(t.size());j++){prev[j]=last[t[j]];last[t[j]]=j;}
            fill(last.begin(),last.end(),int(t.size()));
            for(int j=int(t.size())-1;j>=0;j--){next[j]=last[t[j]];last[t[j]]=j;}
            for(int i=0;i<9;i++){
                auto &y=panel[i];int n=y.size();
                Classes b(y.data(),n);
                int delta[136]={},c[2048]={};
                for(int k:b.sizes)delta[k]=-int(b.byCount[k].size());
                int nonzero=b.sizes.size();
                auto adjust=[&](int k,int change){
                    if(!k)return;
                    nonzero-=delta[k]!=0;delta[k]+=change;nonzero+=delta[k]!=0;
                };
                for(int e=0;e<int(t.size());e++){
                    int s=e+1-n;
                    if(s>0){int &v=c[t[s-1]];adjust(v,-1);--v;adjust(v,1);}
                    int &v=c[t[e]];adjust(v,-1);++v;adjust(v,1);
                    if(s<0)continue;
                    cnt[i]++;
                    int alt[136]={};
                    for(int j=s;j<=e;j++)if(prev[j]<s){
                        int k=1;for(int a=next[j];a<=e;a=next[a])k++;
                        ++alt[k];
                    }
                    bool ok=true;
                    for(int k:b.sizes)if(alt[k]!=int(b.byCount[k].size()))ok=false;
                    // If all nonempty bins agree they already account for n cells.
                    assert(ok==!nonzero);
                    if(!ok)continue;
                    hits[i]++;
                    int d=minimum(Classes(t.data()+s,n),b,n);
                    if(d<best[i]){best[i]=d;ties[i]=0;r0[i]=r+1;s0[i]=s;}
                    if(d==best[i])ties[i]++;
                }
            }
        }
        for(int i=0;i<9;i++)out<<book.lang<<" "<<arms[arm]<<" "<<names[i]<<" "<<cnt[i]<<" "
            <<hits[i]<<" "<<(hits[i]?best[i]:-1)<<" "<<ties[i]<<" "<<r0[i]<<" "<<s0[i]<<endl;
        cerr<<book.lang<<arms[arm]<<" "<<chrono::duration<double>(Clock::now()-start).count()<<" seconds cumulative\n";
    }
}
