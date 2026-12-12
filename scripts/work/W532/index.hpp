#pragma once
#include "common.hpp"
Data d;
struct Set {
    uint64_t bits[16]={};
    void insert(int a){bits[a/64]|=1ULL<<(a%64);}
    bool has(int a)const{return bits[a/64]>>(a%64)&1;}
    void remove(int a){bits[a/64]&=~(1ULL<<(a%64));}
    bool any()const{
        uint64_t h=0;
        for(auto u:bits)h|=u;
        return h!=0;
    }
    void intersect(const Set& x){for(int i=0;i<16;++i)bits[i]&=x.bits[i];}
    void subtract(const Set& x){for(int i=0;i<16;++i)bits[i]&=~x.bits[i];}
    bool operator==(const Set& o)const{return equal(bits,bits+16,o.bits);}
};
struct Index {
    Set eq[135][135];
    vector<Pair> ties[1000];
    void build(int b){
        for(int a=0;a<1000;++a){
            auto& w=d.wire[a][b];
            for(int j=1;j<d.len[b];++j)for(int i=0;i<j;++i)if(w[j]==w[i]){
                eq[j][i].insert(a);
                ties[a].emplace_back(i,j);
            }
        }
    }
} index_by_panel[9];
// Direct test on candidates of the reverse scan via all same-residue pairs.
bool check(const B* x,const B* y,const int* q,int n,const int* previous,int start){
    for(int j=n-1;j>=0;--j)
        for(int i=previous[start+j]-start;i>=0;i=previous[start+i]-start){
            assert(q[i]==q[j]);
            if((x[i]==x[j])!=(y[i]==y[j]))return false;
        }
    return true;
}
long long windows=0,candidates=0;
Set hits(const Book& k,int m,int b,Set pending,bool reverse,char t,int prefix,const vector<vector<int>>* lines=nullptr,int required=0){
    const Index& idx=index_by_panel[b];
    int n=prefix?prefix:d.len[b];
    Set found;
    for(int r=0;r<50&&pending.any();++r){
        int ri=reverse?49-r:r;
        auto& z=k.runs[ri];
        int len=int(z.size());
        vector<int> q(len),link(len),prev(len);
        int h=0;
        int states=lines?m*(1+*max_element((*lines)[ri].begin(),(*lines)[ri].end())):m;
        vector<array<int,40>> hist(states);
        vector<int> pos(states,-1);
        for(auto& row:hist)row.fill(-1);
        for(int j=0;j<len;++j){
            q[j]=h+(lines?m*(*lines)[ri][j]:0);
            prev[j]=pos[q[j]]; pos[q[j]]=j;
            h=(h+k.step(z[j],t))%m;
        }
        // Every source equality class is connected by consecutive visits.
        // Generate in opposite directions and scan opposite ends first.
        for(int a=0;a<len;++a){
            int j=reverse?len-1-a:a;
            int& last=hist[q[j]][z[j]];
            link[j]=last; last=j;
        }
        for(int u=0;u+d.len[b]<=len;++u){
            int s=reverse?len-d.len[b]-u:u;
            ++windows;
            Set match=pending;
            int repeats=0;
            for(int j=0;j<n;++j){
                int i=reverse?s+n-1-j:s+j;
                int a=link[i]-s;
                if(a<0||a>=n)continue;
                ++repeats;
                match.intersect(reverse?idx.eq[a][i-s]:idx.eq[i-s][a]);
                if(!match.any())break;
            }
            if(repeats<required||!match.any())continue;
            for(int w=0;w<16;++w){
                auto v=match.bits[w];
                while(v){
                    int a=64*w+__builtin_ctzll(v);
                    v&=v-1;
                    ++candidates;
                    bool ok=true;
                    if(reverse){
                        ok=check(z.data()+s,d.wire[a][b].data(),q.data()+s,n,prev.data(),s);
                    }else{
                        for(auto [i,j]:idx.ties[a])if(j<n&&q[s+i]==q[s+j]&&z[s+i]!=z[s+j]){
                            ok=false;break;
                        }
                    }
                    if(ok){found.insert(a);pending.remove(a);}
                }
            }
            if(!pending.any())return found;
        }
    }
    return found;
}
