#include "timing.hpp"
#include <memory>

constexpr int End=36;
using Window=array<U,End>;
struct Link {
    int child=0,next=0;
    U symbol=0,need[2]={9,9};
};
struct Bank {
    vector<Link> nodes{1};
    int a,limit;
    I count[2][9]={};
    uint64_t hash=0;
    int child(int v,int code)const{
        for(int x=nodes[v].child;x;x=nodes[x].next)if(nodes[x].symbol==code)return x;
        return 0;
    }
    int present(int v,int k)const {
        return (nodes[v].need[0]<=k)+2*(nodes[v].need[1]<=k);
    }
    void add(const Text &book,int start,int cut,int lang,bool rev){
        int need=max(0,start+cut+64-int(book.size()));
        if(need>8)return;
        int seen[30]={},v=0;
        for(int k=need;k<=8;++k)++count[lang][k];
        hash=hash*1000000007+start*257+cut;
        for(int t=0;t<=limit;++t) {
            nodes[v].need[lang]=min<int>(nodes[v].need[lang],need);
            if(t==limit)break;
            int c=book[start+t+(t>=a?cut:0)];
            int code;
            if(rev){
                if(!seen[c])seen[c]=t+1;
                code=seen[c];
            }else{
                code=seen[c]?1+t-seen[c]:0;
                seen[c]=t+1;
            }
            int u=child(v,code);
            if(!u) {
                u=nodes.size();
                nodes.push_back({0,nodes[v].child,U(code)});
                nodes[v].child=u;
            }
            v=u;
        }
    }
    Bank(const array<Text,2> &books,int a,int limit,bool rev):a(a),limit(limit){
        nodes.reserve(a?2000000:11000000);
        for(int l=0;l<2;++l) {
            const auto &b=books[l];
            int space=spaceCode[l];
            if(rev){
                // Enumerate the word list and look up its end at the next word.
                vector<int> words;
                for(int i=0;i<int(b.size());++i)if(b[i]!=space && (!i||b[i-1]==space))words.push_back(i);
                for(int i:words){
                    if(i+64>int(b.size()))break;
                    auto p=lower_bound(words.begin(),words.end(),i+a);
                    if(p==words.end() || *p!=i+a || p+1==words.end())continue;
                    int cut=p[1]-p[0];
                    add(b,i,cut-1,l,true);
                    add(b,i,cut,l,true);
                }
            }else{
                for(int i=0;i+64<=int(b.size());++i){
                    if((i && b[i-1]!=space) || (a && b[i+a-1]!=space))continue;
                    int j=i+a;
                    while(j<int(b.size()) && b[j]!=space)++j;
                    if(j==int(b.size()))continue;
                    for(int extra:{0,1})add(b,i,j-i-a+extra,l,false);
                }
            }
        }
    }
};
struct Input {
    Model m{};
    Window wire{};
    string tag;
    void read(int limit){
        cin>>tag>>m.seed>>m.extra;
        m.n=83;
        for(auto &c:m.deck){int j;cin>>j;c=j;}
        for(int i=0;i<limit;++i){int j;cin>>j;wire[i]=j;}
        assert(cin);
    }
};
struct Result {
    Budget budget{};
    uint64_t hash=0;
    int best[2]={-1,-1};
    I paths[2]={};
    void add(int depth,int present,int limit){
        for(int l:{0,1})if(present>>l&1){
            best[l]=max(best[l],depth);
            paths[l]+=depth==limit;
        }
    }
    bool operator==(const Result &o)const{
        return budget.visits==o.budget.visits && hash==o.hash && best[0]==o.best[0] &&
            best[1]==o.best[1] && paths[0]==o.paths[0] && paths[1]==o.paths[1];
    }
};
struct WordWalk{
    const Bank &bank;
    const Input &in;
    const Tables &tables;
    int k;
    int end[83]={},seen[83]={};
    Result out{};
    // In the direct walk a clock may move cards without advancing the source.
    void forward(Deck d,int t,int u,int v,int q){
        int r=find(d.begin(),d.end(),in.wire[t])-d.begin();
        if(!r)return;
        int prior=seen[r],old=end[r];
        if(t<bank.a || t>=bank.a+k) {
            ++u;
            v=bank.child(v,prior?u-prior:0);
            if(!v || !bank.present(v,k))return;
            seen[r]=u;
        }
        int live=bank.present(v,k);
        out.add(t+1,live,bank.limit);
        if(t+1<bank.limit)for(int e=old?old-1:0;e<2;++e) {
            out.budget.visit();
            end[r]=e+1;
            int base=e?r:1,n=e?83-r:r;
            Deck x=d;
            swap(x[0],x[r]);
            for(int j=n-1;j>=1;--j)swap(x[base+j],x[base+tables.offsets[q+n][j]]);
            int z=q+n-1+in.m.extra;
            out.hash=out.hash*1315423911ULL+((z*83+r)*2+e)*4+live;
            forward(x,t+1,u,v,z);
            if(old)break;
        }
        end[r]=old;
        seen[r]=prior;
    }
    // Positions of future cards only. Store actual clock of first trusted use
    // and subtract the omitted span from the equality code where needed.
    void backward(Window p,int t,int v,int q){
        int r=p[t];
        if(!r)return;
        int first=seen[r],old=end[r];
        if(!(bank.a<=t && t<bank.a+k)){
            if(!first)seen[r]=t+1;
            int code=seen[r]-(seen[r]>bank.a?k:0);
            v=bank.child(v,code);
            if(!v || !bank.present(v,k)){seen[r]=first;return;}
        }
        int live=bank.present(v,k);
        out.add(t+1,live,bank.limit);
        if(t+1<bank.limit)for(int e=0;e<2;++e)if(!old || e+1==old){
            out.budget.visit();
            end[r]=e+1;
            auto &dst=tables.dest[q][2*r+e];
            Window x=p;
            for(int j=t+1;j<bank.limit;++j)x[j]=dst[p[j]];
            int z=q+(e?82-r:r-1)+in.m.extra;
            out.hash=out.hash*1315423911ULL+((z*83+r)*2+e)*4+live;
            backward(x,t+1,v,z);
        }
        end[r]=old;
        seen[r]=first;
    }
    void run(bool rev){
        int live=bank.present(0,k);
        out.add(0,live,bank.limit);
        if(!live)return;
        if(!rev)forward(in.m.deck,0,0,0,0);
        else {
            Window start{};
            auto &d=in.m.deck;
            for(int t=0;t<bank.limit;++t)start[t]=find(d.begin(),d.end(),in.wire[t])-d.begin();
            backward(start,0,0,0);
        }
    }
};
int main(){
    int n,limit,lo,hi;
    cin>>n>>limit>>lo>>hi;
    vector<Input> tasks(n);
    map<I,unique_ptr<Tables>> cache;
    for(auto &c:tasks){
        c.read(limit);
        if(!cache.count(c.m.seed))cache[c.m.seed]=make_unique<Tables>(c.m.seed);
    }
    array<Text,2> books;
    for(Text &b:books){string path;cin>>path;b=readtext(path);}
    int first,upto;
    cin>>first>>upto;
    assert(cin);
    double total[2]={};
    for(int a=lo;a<=hi;++a){
        vector<Result> results;
        uint64_t code=0;
        for(int rev:{0,1}){
            auto begin=clock();
            Bank lib(books,a,limit,rev);
            if(rev)assert(lib.hash==code);
            else code=lib.hash;
            int id=0;
            for(int k=first;k<=upto;++k)for(auto &input:tasks) {
                WordWalk w{lib,input,*cache[input.m.seed],k};
                w.run(rev);
                auto &r=w.out;
                if(!rev)results.push_back(r);
                else {
                    assert(results.at(id++)==r);
                    cout<<a<<" "<<k<<" "<<input.tag<<" "<<r.budget.visits<<" "<<r.hash;
                    for(int j:{0,1})cout<<" "<<lib.count[j][k]<<" "<<r.best[j]<<" "<<r.paths[j];
                    cout<<"\n";
                }
            }
            total[rev]+=double(clock()-begin)/CLOCKS_PER_SEC;
            cerr<<a<<" "<<rev<<" "<<total[rev]<<endl;
            cout.flush();
        }
        if(max(total[0],total[1])>850)break;
    }
}
