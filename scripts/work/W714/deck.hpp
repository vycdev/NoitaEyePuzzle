#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>
#include <set>
#include <utility>
#include <sstream>
using namespace std;

using U = uint8_t;
using I = int64_t;
using Deck = array<U,83>;
using Text = vector<U>;
const string lang[2]={"EN","FI"};
const int spaceCode[2]={26,29};

Text readtext(string name) {
    ifstream f(name,ios::binary);
    assert(f);
    Text a(istreambuf_iterator<char>{f},{});
    return a;
}
struct Setting {
    Deck d,q[2];
    void load(istream &f) {
        for(auto ptr : {&d,&q[0],&q[1]}) {
            f.read((char*)ptr->data(),83);
            assert(f);
        }
    }
    Deck move(Deck d,int r,int a) const {
        swap(d[0],d[r]);
        Deck next;
        for(int i=0;i<83;++i) next[i]=d[q[a][i]];
        return next;
    }
};
vector<Setting> settings(int n=12) {
    ifstream f("audit.in",ios::binary);
    vector<Setting> v(n);
    for(auto &s:v) s.load(f);
    return v;
}
Text excerpt(int cell,int panel) {
    static const Text wire=readtext("wire");
    int i=67*panel+1+2*(cell%2);
    return Text(wire.begin()+i,wire.begin()+i+64);
}
struct Budget {
    I visits=0,joins=0;
    void visit(){ if(visits==50000000) throw 1; ++visits; }
    void join(){ if(joins==2000000) throw 2; ++joins; }
};

// Each transition is the distance since the previous use, or zero when new.
// The original offsets are kept in linked lists at terminal nodes.
struct Node { int child=0, sibling=0, count=0, head=-1, gap=0; };
struct Trie {
    vector<Node> nodes;
    vector<int> link;
    int depth;
    int edge(int x,int gap) const {
        for(int k=nodes[x].child;k;k=nodes[k].sibling)
            if(nodes[k].gap==gap) return k;
        return 0;
    }
    void add(const Text &book,int start) {
        int x=0;
        int last[83]={};
        ++nodes[x].count;
        for(int i=1;i<=depth;++i) {
            U l=book[start+i-1];
            int gap=last[l]?i-last[l]:0;
            last[l]=i;
            int k=edge(x,gap);
            if(!k) {
                k=nodes.size();
                nodes.push_back({0,nodes[x].child,0,-1,gap});
                nodes[x].child=k;
            }
            x=k;
            ++nodes[x].count;
        }
        link[start]=nodes[x].head;
        nodes[x].head=start;
    }
    Trie(const Text &book,int space,int depth,int limit=0,int avail=64,bool words=true)
        :nodes(1),link(book.size(),-1),depth(depth) {
        for(int i=0;i+avail<=(int)book.size();++i) {
            if(words && i && book[i-1]!=space) continue;
            add(book,i);
            if(nodes[0].count==limit) break;
        }
    }
    template<class Fn>
    void each(int node,const Fn &f) const {
        for(int i=nodes[node].head;i!=-1;i=link[i]) f(i);
        for(int k=nodes[node].child;k;k=nodes[k].sibling) each(k,f);
    }
};
struct Tally {
    array<I,65> paths{},mass{};
    int last=0;
};
// Independently traverse physical decks with one history per slot.
struct Physical {
    const Setting &s;
    const Trie &trie;
    const Text &wire;
    Budget &budget;
    U prior[83]={}, action[83]={}, ranks[64]={};
    Tally tally{};
    bool freeActions=false;
    template<class Fn>
    void walk(const Deck &d,int x,int t,int n,const Fn &emit) {
        ++tally.paths[t];
        tally.mass[t]+=trie.nodes[x].count;
        tally.last=max(tally.last,t);
        if(t==n) { emit(x,d); return; }
        int r=find(d.begin(),d.end(),wire[t])-d.begin();
        assert(r<83);
        if(!r) return;
        int old=prior[r];
        int child=trie.edge(x,old?t+1-old:0);
        if(!child) return;
        prior[r]=t+1;
        ranks[t]=r;
        int low=old && !freeActions?action[r]:0, high=old && !freeActions?low+1:2;
        for(int a=low;a<high;++a) {
            budget.visit();
            action[r]=a;
            walk(s.move(d,r,a),child,t+1,n,emit);
        }
        prior[r]=old;
    }
};
