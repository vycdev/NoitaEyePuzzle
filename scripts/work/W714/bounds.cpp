#include "pieces.hpp"

// A projected symbol is a fixed letter 0..29 or an unassigned reader 31..112.
struct Path {
    int cell;
    uint32_t pinned;
    Text word;
    int pieces=0,edit=0,maxpiece=0;
};
using Grouped=map<uint32_t,vector<Path>>;
using Bits=uint32_t;
using Masks=array<Bits,30>;

Masks allowed(const Path &p){
    Masks out{};
    for(int j=0;j<int(p.word.size());++j) {
        int c=p.word[j];
        if(c<30) out[c]|=1u<<j;
        else for(int i=0;i<30;++i) if(!(p.pinned>>i&1)) out[i]|=1u<<j;
    }
    return out;
}

// Semi-global edit distance. A free initial row means no carry-in to Ph.
int distanceBits(const Text &book,const Path &p) {
    auto eq=allowed(p);
    Bits positive=~Bits(0), negative=0;
    int score=p.word.size(),best=score;
    Bits high=1u<<(score-1);
    for(auto c:book) {
        Bits m=eq[c], xv=m|negative;
        Bits xh=(((m&positive)+positive)^positive)|m;
        Bits ph=negative|~(xh|positive),mh=positive&xh;
        score+=int(bool(ph&high))-int(bool(mh&high));
        best=min(score,best);
        ph<<=1;
        mh<<=1;
        positive=mh|~(xv|ph);
        negative=ph&xv;
    }
    return best;
}
// Independently relax the edit grid one source character at a time.
// The previous row is retained in-place with an explicit diagonal.
int distanceDP(const Text &book,const Path &p) {
    int n=p.word.size();
    U row[25];
    int best=n;
    for(int j=0;j<=n;++j) row[j]=j;
    for(int c:book) {
        int diag=0,left=0;
        bool occupied=p.pinned>>c&1;
        for(int i=1;i<=n;++i){
            int up=row[i],x=p.word[i-1];
            int mismatch=x<30?int(x!=c):int(occupied);
            left=min(diag+mismatch,1+min(up,left));
            diag=up;
            row[i]=left;
        }
        best=min(best,left);
    }
    return best;
}

// Query trie contains every projected suffix of every path with the
// given pinned alphabet. Mark reachable nodes in one pass over the book.
struct Edge {
    int child[55]={};
    bool marked=false;
};
struct Factor {
    vector<Edge> nodes;
    bool reverse;
    Bits mask;
    Factor(bool reverse,Bits mask):nodes(1),reverse(reverse),mask(mask){}
    int code(int c,int j,U *seen)const {
        if(c<30 && (mask>>c&1)) return c;
        int previous=seen[c];
        if(reverse) {
            if(!previous) seen[c]=j+1;
            return 30+seen[c];
        }
        seen[c]=j+1;
        return previous?30+j+1-previous:30;
    }
    int path(const Text &w,int start,bool insert) {
        U last[128]={};
        int v=0;
        for(int j=0;j<int(w.size())-start;++j) {
            int a=code(w[start+j],j,last);
            if(!nodes[v].child[a]){
                if(!insert) return j;
                nodes[v].child[a]=nodes.size();
                nodes.emplace_back();
            }
            v=nodes[v].child[a];
            if(!insert && !nodes[v].marked) return j;
        }
        return w.size()-start;
    }
    void solve(const Text &source,vector<Path> &paths) {
        for(auto &p:paths) {
            if(reverse) std::reverse(p.word.begin(),p.word.end());
            for(int i=0;i<int(p.word.size());++i) path(p.word,i,true);
        }
        for(int i=0;i<int(source.size());++i) {
            U last[128]={};
            int v=0;
            for(int t=i;t<int(source.size());++t) {
                int c=source[reverse?source.size()-1-t:t];
                v=nodes[v].child[code(c,t-i,last)];
                if(!v) break;
                nodes[v].marked=true;
                if(t-i==23) break;
            }
        }
        for(auto &p:paths) {
            int n=p.word.size(),longest[24]={};
            for(int i=0;i<n;++i){
                longest[i]=path(p.word,i,false);
                p.maxpiece=max(p.maxpiece,longest[i]);
            }
            if(reverse){
                int dp[25];
                fill(dp,dp+n+1,99);
                dp[0]=0;
                for(int i=0;i<n;++i) for(int j=1;j<=longest[i];++j)
                    dp[i+j]=min(dp[i+j],1+dp[i]);
                p.pieces=dp[n];
                std::reverse(p.word.begin(),p.word.end());
            }else{
                for(int i=0;i<n;){
                    if(!longest[i]) {p.pieces=99;break;}
                    ++p.pieces;
                    i+=longest[i];
                }
            }
        }
    }
};

struct Summary {
    int count=0,minpieces=99,minedit=99,longest=0;
    I host[25]={},dist[25]={};
    uint64_t hash=14695981039346656037ull;
    void put(const Path &p){
        ++count;
        minpieces=min(minpieces,p.pieces);
        minedit=min(minedit,p.edit);
        longest=max(longest,p.maxpiece);
        if(p.pieces<99) ++host[p.pieces];
        ++dist[p.edit];
        hash=(hash^uint64_t(625*p.pieces+25*p.edit+p.maxpiece))*1099511628211ull;
    }
    void show(int l,int cell){
        cout<<l<<' '<<cell<<' '<<count<<' '<<minpieces<<' '<<minedit<<' '<<longest<<' '<<hash;
        for(auto x:host) cout<<' '<<x;
        for(auto x:dist) cout<<' '<<x;
        cout<<endl;
    }
};

int main(int argc,char **argv){
    assert(argc==3);
    int audit=stoi(argv[1]);
    if(stoi(argv[2])) {
        uint32_t mask;
        string s,x;
        while(cin>>mask>>s>>x){
            Text src,w;
            for(auto c:s) src.push_back(c-'A');
            for(size_t i=0;i<x.size();i+=2) w.push_back(stoi(x.substr(i,2),nullptr,16));
            vector<Path> group{{0,mask,w}};
            Factor(audit,mask).solve(src,group);
            auto &p=group[0];
            cout<<p.pieces<<' '<<p.maxpiece<<' '<<(audit?distanceDP:distanceBits)(src,p)<<endl;
        }
        return 0;
    }
    auto menu=settings();
    for(int l=0;l<2;++l) {
        auto book=readtext(lang[l]);
        Grouped all;
        {
            Trie trie(book,spaceCode[l],20,0,20,false);
            Pieces dictionary(book,audit);
            for(int c=0;c<12;++c) {
                auto a=excerpt(c,0),b=excerpt(c,1);
                a.resize(24); b.resize(20);
                Budget budget;
                auto right=collect(book,menu[c],trie,b,b.size(),budget);
                sort(right.begin(),right.end(),[](auto &a,auto &b){
                    return tie(a.off,a.key)<tie(b.off,b.key);
                });
                Splice j{menu[c],dictionary,a,spaceCode[l]+1,budget,{}, {}, {}, {}, {}};
                j.project=[&](const Key &fixed,const U *r,int n){
                    Bits mask=0;
                    U name[83];
                    for(int i=0;i<83;++i) name[i]=i+30;
                    for(int k=0;k<30;++k) if(fixed[k]){
                        name[fixed[k]]=k;
                        mask|=1u<<k;
                    }
                    Text w;
                    for(int t=0;t<n;++t) w.push_back(name[r[t]]);
                    all[mask].push_back({c,mask,w});
                };
                j.run(right);
            }
        }
        Summary totals[12];
        int i=0;
        for(auto &[mask,group]:all){
            Factor(audit,mask).solve(book,group);
            for(auto &p:group) {
                p.edit=audit?distanceDP(book,p):distanceBits(book,p);
                totals[p.cell].put(p);
            }
            cerr<<lang[l]<<" groups "<<++i<<"/"<<all.size()<<" last size "<<group.size()<<endl;
        }
        for(int c=0;c<12;++c) totals[c].show(l,c);
    }
}
