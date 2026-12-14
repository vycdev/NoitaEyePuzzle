#include "stride.cpp"
// Index all 24-character source windows by the first three repeated triples.
// Repeated-letter consecutive pairs also cannot show the same card.
namespace inside {
constexpr int floor_len=24;
constexpr int count=65-floor_len;
using Block=uint64_t;
struct Filter {
    Block starts;
    uint16_t triple[3];
};
struct Window {
    int off,shift,depth;
};
struct View {
    vector<U> text,wire;
    vector<Filter> rules;
    int prev;
    View(const U* s,int n,const U* y,int before):text(s,s+n),wire(y,y+64),prev(before){
        Block ok[floor_len][floor_len]={};
        for(int i=0;i<floor_len;i++) for(int j=i+1;j<floor_len;j++)
            for(int t=0;t<count;t++) if(y[t+i]!=y[t+j]) ok[i][j]|=Block(1)<<t;
        rules.resize(n-floor_len+1);
        for(int i=0;i<(int)rules.size();i++){
            int u[A],v[A]; fill(u,u+A,-1); fill(v,v+A,-1);
            auto& f=rules[i];
            f.starts=(Block(1)<<count)-1;
            int k=0;
            for(int j=0;j<floor_len;j++){
                int a=text[i+j];
                if(v[a]>=0) f.starts&=ok[v[a]][j];
                if(u[a]>=0 && k<3) f.triple[k++]=(u[a]*24+v[a])*24+j;
                u[a]=v[a];v[a]=j;
            }
        }
    }
    int depth(const Wire& w,int i,int s,int top,Mask *required=nullptr)const{
        int last[A];fill(last,last+A,-1);
        Mask strides[A];
        fill(strides,strides+A,bit(83)-2);
        for(int j=0;j<top;j++){
            int a=text[i+j];
            if(last[a]>=0){
                strides[a]&=w.later[s+j][last[a]];
                if(!strides[a]) return j;
            }
            last[a]=s+j;
        }
        if(required) copy(strides,strides+A,required);
        return top;
    }
    vector<Window> collect(const Wire& w,int64_t* hist)const{
        vector<Window> windows;
        Block mask[24*24*24]={};
        mask[0]=~Block(0);
        for(int i=0;i<22;i++) for(int j=i+1;j<23;j++) for(int k=j+1;k<24;k++){
            Block val=0;
            for(int t=0;t<count;t++) if(w.later[t+k][t+j]&w.later[t+j][t+i]) val|=Block(1)<<t;
            mask[(i*24+j)*24+k]=val;
        }
        for(int i=0;i<(int)rules.size();i++){
            auto& f=rules[i];
            Block b=f.starts&mask[f.triple[0]]&mask[f.triple[1]]&mask[f.triple[2]];
            while(b){
                int s=__builtin_ctzll(b);
                b&=b-1;
                int len=depth(w,i,s,min(64-s,(int)text.size()-i));
                if(len>=floor_len){
                    windows.push_back({i,s,len});
                    ++hist[len];
                }
            }
        }
        return windows;
    }
};
using Demand=array<Mask,A>;
vector<Demand> domains(const View& view,const Wire& w,const vector<Window>& candidates,int k){
    vector<Demand> out;
    for(auto& row:candidates) if(row.depth>=k){
        out.emplace_back();
        int t=view.depth(w,row.off,row.shift,k,out.back().data());
        assert(t==k);
    }
    return out;
}
int64_t shared(const vector<Demand>& l,const vector<Demand>& r){
    const Mask all=bit(N)-2;
    int words=(r.size()+63)/64;
    vector<Block> free[A],active[A][N];
    for(int a=0;a<A;a++) free[a].resize(words);
    for(size_t j=0;j<r.size();j++) for(int a=0;a<A;a++){
        Mask m=r[j][a];
        Block flag=Block(1)<<(j%64);
        if(m==all) free[a][j/64]|=flag;
        else while(m){
            int d=(uint64_t)m?__builtin_ctzll((uint64_t)m):64+__builtin_ctzll((uint64_t)(m>>64));
            auto& v=active[a][d];
            if(v.empty()) v.resize(words);
            v[j/64]|=flag; m&=m-1;
        }
    }
    int64_t total=0;
    vector<Block> bits(words);
    for(auto& requirements:l){
        fill(bits.begin(),bits.end(),~Block(0));
        if(r.size()%64) bits.back()=(Block(1)<<(r.size()%64))-1;
        for(int a=0;a<A;a++) if(requirements[a]!=all){
            Mask m=requirements[a];
            const Block* links[3]={}; int h=0;
            while(m){
                int d=(uint64_t)m?__builtin_ctzll((uint64_t)m):64+__builtin_ctzll((uint64_t)(m>>64));
                auto& row=active[a][d];
                if(!row.empty()) links[h++]=row.data();
                m&=m-1;
            }
            assert(h<=2);
            for(int i=0;i<words;i++){
                Block b=free[a][i];
                for(int j=0;j<h;j++) b|=links[j][i];
                bits[i]&=b;
            }
        }
        for(Block b:bits) total+=__builtin_popcountll(b);
    }
    return total;
}
}
using inside::View;
extern "C" View* prepare_view(const U* s,int n,const U* w,int prev){return new View(s,n,w,prev);}
extern "C" void close_view(View* x){delete x;}
extern "C" void search_views(View* a,View* b,const U* deck,int64_t* stats){
    Wire u(N,deck,a->wire.data(),a->prev,L),v(N,deck,b->wire.data(),b->prev,L);
    auto x=a->collect(u,stats);
    auto y=b->collect(v,stats+65);
    for(int k=64;k>=24;k--){
        auto left=inside::domains(*a,u,x,k),right=inside::domains(*b,v,y,k);
        if(left.empty()||right.empty()) continue;
        stats[130+k]=inside::shared(left,right);
        if(stats[130+k]) break;
    }
}
