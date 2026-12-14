#pragma once
#include "deck.hpp"

// One code per bound letter. A code is 2*reader+action, and zero means absent.
using Key = array<U,30>;
struct Hit {
    Key key{};
    int off;
};
using List = vector<Hit>;
List collect(const Text &book,const Setting &s,const Trie &trie,const Text &wire,
             int n,Budget &budget){
    List rows;
    Physical search{s,trie,wire,budget};
    search.walk(s.d,0,0,n,[&](int v,const Deck &){
        trie.each(v,[&](int i){
            Hit h{}; h.off=i;
            for(int t=0;t<n;++t) {
                int r=search.ranks[t];
                h.key[book[i+t]]=2*r+search.action[r];
            }
            rows.push_back(h);
        });
    });
    return rows;
}
bool mergeable(const Key &a,const Key &b) {
    bool used[83]={};
    for(int i=0;i<30;++i) {
        if(a[i] && b[i] && a[i]!=b[i]) return false;
        int r=max(a[i],b[i])/2;
        if(r && used[r]) return false;
        used[r]=true;
    }
    return true;
}
bool split_ok(const Text &book,int a,int b,int u,int v,int common){
    for(int k=0;k<min({common,u,v});++k) if(book[a+k]!=book[b+k]) return false;
    return min(u,v)<=common || book[a+common]!=book[b+common];
}

// Posting lists as bit vectors. For a required (letter,r,a), the other
// record either contains precisely this binding or uses neither endpoint.
struct Directory {
    using Word = uint64_t;
    vector<vector<Word>> letter,slot,same;
    const List &rows;
    int size;
    Directory(const List &ys):letter(30),slot(83),same(30*166),rows(ys),size((ys.size()+63)/64){
        for(auto *table:{&letter,&slot}) for(auto &a:*table) a.resize(size);
        for(int i=0;i<(int)rows.size();++i) {
            Word mask=Word(1)<<(i&63);
            for(int j=0;j<30;++j) if(int v=rows[i].key[j]){
                letter[j][i>>6]|=mask;
                slot[v>>1][i>>6]|=mask;
                auto &a=same[166*j+v];
                if(a.empty()) a.resize(size);
                a[i>>6]|=mask;
            }
        }
    }
    template<class Fn>
    bool query(const Hit &x,Fn accept)const{
        int freq[]={26,29,4,0,8,19,13,14,18,17,11,7,10,20,12,24,3,15,21,6,9,22,1,2,5,16,23,25,27,28};
        struct Rule { const Word *l,*r,*both; };
        Rule rules[30];
        int n=0;
        for(int c:freq) if(int v=x.key[c]){
            auto &a=same[c*166+v];
            rules[n++]={letter[c].data(),slot[v>>1].data(),a.empty()?nullptr:a.data()};
        }
        for(int k=0;k<size;++k){
            Word live=~Word(0);
            for(int j=0;j<n && live;++j){
                auto &p=rules[j];
                live&=~(p.l[k]|p.r[k])|(p.both?p.both[k]:0);
            }
            while(live) {
                int idx=64*k+__builtin_ctzll(live);
                if(idx>=(int)rows.size()) break;
                if(accept(rows[idx])) return true;
                live&=live-1;
            }
        }
        return false;
    }
};

// A common ciphertext prefix fixes names and moves over the shared part.
// Hash on this necessary condition before intersecting other bindings.
int bucket(const Text &book,const Hit &h,int n) {
    int code=0;
    for(int t=0;t<n;++t){
        int c=book[h.off+t];
        code=60*code+2*c+(h.key[c]&1);
    }
    return code;
}

bool supports(const Text &book,const List &x,const List &y,int u,int v,int common,
              Budget &budget,I &queries) {
    if(x.empty() || y.empty()) return false;
    int n=min({u,v,common});
    if(!n){
        Directory index(y);
        for(auto &a:x){
            ++queries;
            if(index.query(a,[&](const Hit &b){
                budget.join();
                assert(mergeable(a.key,b.key));
                assert(split_ok(book,a.off,b.off,u,v,common));
                return true;
            })) return true;
        }
        return false;
    }
    vector<List> yy(3600);
    vector<vector<int>> xx(3600);
    for(auto &b:y) yy[bucket(book,b,n)].push_back(b);
    for(int i=0;i<(int)x.size();++i) xx[bucket(book,x[i],n)].push_back(i);
    for(int k=0;k<3600;++k) if(!xx[k].empty() && !yy[k].empty()) {
        Directory index(yy[k]);
        for(int i:xx[k]){
            const Hit &a=x[i];
            ++queries;
            if(index.query(a,[&](const Hit &b){
                budget.join();
                assert(mergeable(a.key,b.key));
                assert(split_ok(book,a.off,b.off,u,v,common));
                return true;
            })) return true;
        }
    }
    return false;
}
