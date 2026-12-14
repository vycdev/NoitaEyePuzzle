// Shorter joint test. Retain the supplied offsets and the original panel resets.
#include "stride.cpp"
#include <utility>
namespace shorter {
using Word=uint64_t;
struct Post {
    int a,first,second;
    bool operator<(const Post& y)const{return a<y.a;}
};
struct Entry {
    int off;
    vector<Post> firsts;
};
struct Local {
    const Index& index;
    const Wire& w;
    int k;
    vector<Entry> good;
    Local(const Index& idx,const Wire& z,int cut):index(idx),w(z),k(cut){
        State state;
        visit(state,0,(int)idx.rows.size(),0);
    }
    void visit(State& state,int lo,int hi,int t){
        for(int i=lo;i<hi;){
            int end=index.jump[i][t], a=index.rows[i].canon[t];
            auto old=state.q[a];
            int oldt=state.last[a];
            if(!state.step(a,t,w)){
                if(t+1==k){
                    for(int j=i;j<end;j++){
                        int off=index.rows[j].offset;
                        const auto& names=index.rows[j].canon;
                        const auto *text=index.text.data()+off;
                        Entry e{off,{}};
                        int count=0;
                        e.firsts.reserve(k);
                        for(int h=0;h<k;h++) if(names[h]==count){
                            const auto& q=state.q[count++];
                            e.firsts.push_back({text[h],q.b[0],q.d[1]?q.b[1]:-1});
                        }
                        good.push_back(std::move(e));
                    }
                } else visit(state,i,end,t+1);
            }
            state.last[a]=oldt;
            state.q[a]=old;
            i=end;
        }
    }
};
// Right indexed by letter and potential initial slot. A missing letter on
// the right never constrains the left. Retain *both* possibilities on each side.
struct Buckets {
    vector<Word> missing[A],at[A][N+1];
    size_t words;
    int freq[A]={};
    Buckets(const vector<Entry>& v):words((v.size()+63)/64){
        for(auto& row:missing){
            row.resize(words,~Word(0));
            if(v.size()%64) row.back()=(Word(1)<<(v.size()%64))-1;
        }
        for(size_t j=0;j<v.size();j++) for(auto e:v[j].firsts){
            ++freq[e.a];
            Word flag=Word(1)<<(j%64);
            missing[e.a][j/64]^=flag;
            for(int b:{e.first,e.second}) if(b>=0){
                auto& row=at[e.a][b+1];
                if(row.empty()) row.resize(words,0);
                row[j/64]|=flag;
            }
        }
        for(int a=0;a<A;a++) for(auto& row:at[a]) if(!row.empty())
            for(size_t i=0;i<words;i++) row[i]|=missing[a][i];
    }
    const Word* get(int a,int b) const {
        auto& row=at[a][b+1];
        return (row.empty()?missing[a]:row).data();
    }
};
}
extern "C" void shorter_join(Index* idx,const U* deck,int prev,const U* w,const U* z,
                             int k,int64_t cap,int64_t* stats){
    using namespace shorter;
    Wire u(N,deck,w,prev,K),v(N,deck,z,prev,K);
    Local left(*idx,u,k),right(*idx,v,k);
    stats[0]=left.good.size(); stats[1]=right.good.size();
    if(left.good.empty()||right.good.empty()) return;
    Buckets bits(right.good);
    for(auto& e:left.good){
        sort(e.firsts.begin(),e.firsts.end(),[&](Post a,Post b){return bits.freq[a.a]>bits.freq[b.a];});
        const Word* first[A]; const Word* second[A];
        int n=0;
        for(auto x:e.firsts){
            first[n]=bits.get(x.a,x.first);
            second[n++]=bits.get(x.a,x.second);
        }
        for(size_t m=0;m<bits.words;m++){
            Word mask=~Word(0);
            for(int h=0;h<n && mask;h++) mask&=first[h][m]|second[h][m];
            while(mask){
                int j=64*m+__builtin_ctzll(mask);
                mask&=mask-1;
                if(stats[2]>=cap) {stats[3]=1; return;}
                stats[2]++;
                int why;
                int t=prefix(u,v,idx->text.data()+e.off,idx->text.data()+right.good[j].off,K,why);
                if(t>=k) stats[4+t]++;
            }
        }
    }
}
