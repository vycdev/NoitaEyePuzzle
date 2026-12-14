// Pre-normalized labels. A prefix is one common state, not recovered plaintext.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <vector>
using namespace std;
using Deck=array<unsigned char,83>;
using Word=vector<unsigned char>;
using Set=bitset<83>;
Deck ident;
struct Tree{
    map<int,Tree> kids;
    vector<pair<int,int>> check;
    void insert(const Word &w,int stop,int look,int start=0){
        for(int i=start;i<(int)w.size()&&i<start+look;++i)check.emplace_back(w[i],i-start);
        if(start+1<stop)kids[w[start]].insert(w,stop,look,start+1);
    }
    void dedup(){
        sort(check.begin(),check.end(),[](auto a,auto b){
            return a.second==b.second?a.first<b.first:a.second<b.second;
        });
        check.erase(unique(check.begin(),check.end()),check.end());
        for(auto &kv:kids)kv.second.dedup();
    }
};
struct Product{
    Word read;
    vector<Deck> q,inv;
    vector<int> allowed[83];
    Set reach[141];
    bool physical;
    int look=0,visits=0;
    bool cap=false;
    void prep(bool safe){
        Set R;
        for(auto x:read)R.set(x);
        reach[0]=R;
        inv.resize(q.size());
        for(int i=0;i<int(q.size());++i){
            Deck z=q[i];
            sort(z.begin(),z.end());assert(z==ident);
            for(int j=0;j<83;++j)inv[i][q[i][j]]=j;
            for(int x:read){
                bool ok=true;
                if(safe){
                    if(!physical)ok=!R[inv[i][x]];
                    else for(int p:read)if(q[i][p]==x)ok=false;
                }
                if(ok)allowed[x].push_back(i);
            }
        }
        for(int x:read)assert(!allowed[x].empty());
        look=1;
        while(look<140&&!reach[look-1].all()){
            for(int i=0;i<(int)q.size();++i)for(int j=0;j<83;++j){
                if(physical){
                    if(reach[look-1][inv[i][j]])reach[look].set(j);
                }else if(reach[look-1][j])reach[look].set(q[i][j]);
            }
            look++;
        }
    }
    bool visit(const Tree &node,const Deck &d){
        if(visits==100000){cap=true;return false;}
        visits++;
        for(auto [c,j]:node.check){
            int r=physical?find(d.begin(),d.end(),c)-d.begin():d[c];
            if(!reach[j][r])return false;
        }
        for(auto &kv:node.kids){
            int c=kv.first;
            int r=physical?find(d.begin(),d.end(),c)-d.begin():d[c];
            bool possible=false;
            for(int a:allowed[r]){
                Deck next;
                if(physical)for(int j=0;j<83;++j)next[j]=d[q[a][j]];
                else for(int j=0;j<83;++j)next[j]=inv[a][d[j]];
                if(visit(kv.second,next)){possible=true;break;}
                if(cap)return false;
            }
            if(!possible)return false;
        }
        return true;
    }
#ifdef W675_PROOFS
#include "contradictions.hpp"
#endif
    string solve(const vector<Word> &panel,int len){
        cap=false;visits=0;
        Tree root;
        for(auto &w:panel)root.insert(w,min(len,(int)w.size()),look);
        root.dedup();
#ifdef W675_PROOFS
        bool hit=checked(root);
#else
        bool hit=visit(root,ident);
#endif
        return cap?"cap":hit?"open":"closed";
    }
    void plant(){
        vector<Word> panel;
        for(int m=0;m<9;m++){
            Deck d=ident;
            Word w;
            for(int j=0;j<100;j++){
                int r=read[(j*7+(j<8?0:m))%read.size()];
                w.push_back(d[r]);
                int i=allowed[r][0];
                Deck z=d;
                for(int k=0;k<83;k++)d[k]=z[q[i][k]];
            }
            panel.push_back(w);
        }
        assert(solve(panel,12)=="open"&&solve(panel,140)=="open");
    }
};
void toy(bool physical){
    Product t;
    t.physical=physical;t.read={1,2};
    t.q={ident,ident};
    int toyRows[2][4]={{1,0,2,3},{0,2,3,1}};
    for(int i:{0,1})copy(toyRows[i],toyRows[i]+4,t.q[i].begin());
    t.prep(false);
    assert(t.solve({{1,0}},2)=="open"&&t.solve({{1,3}},2)=="open");
    assert(t.solve({{1,0},{1,3}},2)=="closed");
    vector<pair<Word,Word>> paths;
    vector<Word> all;
    for(int k=0;k<64;++k){
        Word out,rows,ct;Deck d=ident;
        for(int j=0;j<3;j++){
            int b=(k>>(2*j))&3;
            ct.push_back(b);
            out.push_back(d[1+b/2]);
            rows.push_back(b%2);
            Deck z=d;
            for(int i=0;i<4;i++)d[i]=z[toyRows[b%2][i]];
        }
        all.push_back(ct);
        paths.emplace_back(out,rows);
    }
    set<pair<Word,Word>> legal;
    for(auto &a:paths)for(auto &b:paths){
        bool works=true;
        for(int j=0;j<3&&a.first[j]==b.first[j];j++)if(a.second[j]!=b.second[j])works=false;
        if(works)legal.emplace(a.first,b.first);
    }
    for(auto &a:all)for(auto &b:all)
        assert((t.solve({a,b},3)=="open")==bool(legal.count({a,b})));
}
#ifndef W675_PROOFS
int main(int argc,char **argv){
    assert(argc==3);
    auto start=chrono::steady_clock::now();
    bool physical=string(argv[2])=="physical";
    iota(ident.begin(),ident.end(),0);
    toy(physical);
    ifstream in(argv[1]);
    auto card=[&](){int x;in>>x;assert(in&&x>=0&&x<83);return x;};
    string group,tag,deck,frame;
    int n,m,safe,total=0;
    cout<<"group tag deck frame short states12 full statesAll\n";
    while(in>>group>>tag>>deck>>frame>>n>>m>>safe){
        Product t;
        t.physical=physical;
        t.read.resize(n);for(auto &x:t.read)x=card();
        t.q.resize(m);for(auto &q:t.q)for(auto &x:q)x=card();
        t.prep(safe);
        t.plant();
        vector<Word> panel;
        for(int j=0;j<9;j++){
            int length;in>>length;
            Word ct(length);for(auto &x:ct)x=card();
            panel.push_back(ct);
        }
        string early=t.solve(panel,12);
        int v=t.visits;
        string last="skip";
        int f=0;
        if(early!="closed"){
            last=t.solve(panel,140);
            f=t.visits;
        }
        cout<<group<<" "<<tag<<" "<<deck<<" "<<frame<<" "<<early<<" "<<v<<" "<<last<<" "<<f<<"\n";
        total++;
    }
    assert(in.eof()&&total==282);
    cerr<<"toy 4096 plants "<<total<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
}
#endif
