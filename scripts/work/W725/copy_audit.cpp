// Second paired proof, different ordering of witnesses, suffix and checksum.
// Projected vectors keep required ranks by AND. Use sparse clearing of cells.
#include <cstdint>
#include <array>
#include <iostream>
#include <vector>
#include <algorithm>
#include <cassert>
#include <random>
using namespace std;
using U=unsigned __int128;
using I=int64_t;
struct Line { U must,zero,one; };
struct Query { int r,child[2]; };
struct Map {
    vector<int> used;
    vector<int> idx;
    vector<Line> cells;
    void append(int j,Line x,I &merged) {
        if(idx[j]==0) {
            used.push_back(j);idx[j]=used.size();
            if(cells.size()>=used.size())cells[used.size()-1]=x;
            else cells.push_back(x);
        }else{
            ++merged;
            Line &l=cells[idx[j]-1];
            l.must&=x.must;
            l.zero|=x.zero;
            l.one|=x.one;
        }
    }
    void reset() {
        for(int j:used)idx[j]=0;
        used.clear();
    }
};
struct Verify {
    int len,bank,choices,digits,budget;
    vector<vector<Query>> stages;
    vector<int> shift;
    int factor[2][83];
    Map pool[2];
    I nodes=0,questions=0,steps=0,writes=0,merged=0,live=0,early=0,counts[3]{},cuts=0;
    int hi=0;
    bool possible(int i,int h,int slack,U occupied,U ones,int width) {
        int mask=(1<<width)-1;
        Map *source=pool,*dest=pool+1;
        source->append(h,{occupied,occupied^ones,ones},merged);
        for(;i<len && !source->used.empty();++i){
            int n=shift[i],k=shift[i+1];
            int states=(1<<n)-1;
            steps+=source->used.size();
            int pos=0;
            for(int j:source->used) {
                auto a=stages[i][j&states];
                U f=U(1)<<a.r;
                auto x=source->cells[pos++];
                int high=j>>n;
                bool fresh=!(x.must&f) && (high>>width)<slack;
                for(int b:{1,0}) {
                    int to=a.child[b];
                    if(to<0)continue;
                    bool seen=((b?x.one:x.zero)&f);
                    if(!fresh&&!seen)continue;
                    Line after{x.must|f,b?(x.zero&~f):(x.zero|f),b?(x.one|f):(x.one&~f)};
                    if(fresh){
                        int plus=(high^(factor[b][a.r]&mask))+(1<<width);
                        ++writes;
                        dest->append((plus<<k)|to,after,merged);
                    }
                    if(seen){
                        ++writes;
                        dest->append((high<<k)|to,after,merged);
                    }
                }
            }
            source->reset();swap(source,dest);
        }
        hi=max(hi,i);
        bool res=source->used.size();
        source->reset();
        return res;
    }
    // Opposite bit order and an explicit pending stack of prefix constraints.
    struct Prefix {int i,h,d,room;U fixed,ones;};
    int verify(){
        vector<Prefix> stack{{0,0,0,bank,0,0}};
        while(!stack.empty()){
            if(nodes==budget)return -1;
            ++nodes;
            auto p=stack.back();stack.pop_back();
            while(p.i<len) {
                auto q=stages[p.i][p.h];
                U u=U(1)<<q.r;
                if(p.fixed&u){
                    int b=bool(p.ones&u);
                    if(q.child[b]==-1){++cuts;break;}
                    p.h=q.child[b];++p.i;
                    continue;
                }
                if(!p.room){++cuts;break;}
                if(q.child[1]<0 || q.child[0]<0){
                    p.fixed|=u;
                    if(q.child[0]==-1)p.ones|=u;
                    p.h=max(q.child[0],q.child[1]);++p.i;--p.room;
                    continue;
                }
                if(p.d==choices){
                    ++questions;
                    for(int t=0;t<3;++t){
                        ++counts[t];
                        if(!possible(p.i,p.h,p.room,p.fixed,p.ones,digits+2*t))break;
                        if(t==2)++live;
                    }
                    break;
                }
                for(int b:{0,1})stack.push_back({p.i+1,q.child[b],p.d+1,p.room-1,p.fixed|u,p.ones|(b?u:0)});
                break;
            }
            if(p.i==len)++early;
        }
        return bool(live||early);
    }
    void run(){
        stages.resize(len);
        shift.resize(len+1);
        for(int i=0;i<len;++i){
            int n;cin>>n;
            stages[i].resize(n);
            for(auto &q:stages[i])cin>>q.r>>q.child[0]>>q.child[1];
            for(int x=n-1;x;x/=2)++shift[i];
        }
        assert(cin);
        mt19937 gen(725);
        for(auto &row:factor)for(int &v:row)v=gen()&65535;
        int maxh=*max_element(shift.begin(),shift.end());
        for(auto &m:pool)m.idx.resize((bank-choices+1)<<(maxh+digits+4));
        int result=len?verify():0;
        cout<<result<<' '<<nodes<<' '<<questions<<' '<<steps<<' '<<writes<<' '<<merged<<' '
            <<live<<' '<<early<<' '<<hi;
        for(auto v:counts)cout<<' '<<v;
        cout<<' '<<cuts<<'\n';
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    for(;;) {
        Verify c;
        if(!(cin>>c.len>>c.bank>>c.choices>>c.digits>>c.budget))break;
        c.run();
    }
}
