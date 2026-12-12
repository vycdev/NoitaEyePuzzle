// Equality intersections through guaranteed retained prefixes.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <unordered_set>
#include <vector>
using namespace std;
using Mask=unsigned __int128;
using Seq=vector<int>;
using Index=unordered_set<string>;
using Packet=vector<Seq>;
Mask bit(int a){return Mask(1)<<a;}

string pattern(const Seq& s,int width,bool first){
    int prev[1024]={};
    string p;
    for(int j=0;j<width;j++){
        assert(s[j]>=0 && s[j]<1024);
        int &v=prev[s[j]];
        if(first){
            if(!v)v=j+1;
            p+=char(v);
        }else{
            p+=char(v?j+1-v:0);
            v=j+1;
        }
    }
    return p;
}

struct Search{
    Mask adj[128]={}, banned=0;
    Seq x, kept, order;
    int width;
    vector<Index>& db;
    vector<long long> hits;
    long long leaves=0;
    Search(const Packet& ys,int h,int w,vector<Index>& index):x(ys[h]),width(w),db(index),hits(db.size()){
        for(auto &y:ys){
            banned|=bit(y.back());
            for(int j=1;j<int(y.size());j++){
                adj[y[j]]|=bit(y[j-1]); adj[y[j-1]]|=bit(y[j]);
            }
        }
        for(int v:x) if(find(order.begin(),order.end(),v)==order.end())order.push_back(v);
    }

    void check(bool first){
        leaves++;
        auto p=pattern(kept,width,first);
        for(int k=0;k<int(db.size());k++)hits[k]+=db[k].count(p);
    }

    void visit(int j,Mask prefix,Mask other){
        if(int(kept.size())==width){check(false);return;}
        assert(j<int(x.size()));
        int a=x[j];
        if(!(prefix&bit(a))){
            kept.push_back(a);
            visit(j+1,prefix,other|bit(a));
            kept.pop_back();
        }
        if(!(other&bit(a)))visit(j+1,prefix|bit(a),other|adj[a]);
    }

    // Add each new removed class in first appearance order. Only signs before
    // the current retained endpoint can change that projected prefix.
    void replay(int next,Mask removed){
        kept.clear();
        int limit=0;
        Mask seen=0;
        for(int a:x){
            if(!(seen&bit(a))){seen|=bit(a);limit++;}
            if(!(removed&bit(a)))kept.push_back(a);
            if(int(kept.size())==width)break;
        }
        assert(int(kept.size())==width);
        check(true);
        for(int k=next;k<limit;k++){
            int a=order[k];
            if(!(banned&bit(a)) && !(adj[a]&removed))replay(k+1,removed|bit(a));
        }
    }
    void dump(){
        cout<<width<<" "<<leaves;
        for(auto n:hits)cout<<" "<<n;
        cout<<endl;
    }
};

Seq read(){
    int n;cin>>n;
    Seq x(n);
    for(auto &a:x)cin>>a;
    assert(cin);
    return x;
}

#ifndef LOCAL_POOLS
int main(){
    for(int c=0;c<25;c++){
        Seq t=read(),good=read(),bad=read();
        for(bool first:{false,true}){
            int w=first?40:44;
            vector<Index> test(1);
            test[0].insert(pattern(t,w,first));
            for(auto &y:{good,bad}){
                Search z({y},0,w,test);
                if(first)z.replay(0,0);else z.visit(0,0,z.banned);
                assert(bool(z.hits[0])==(y==good));
            }
        }
    }
    Packet ys;
    for(int i=0;i<9;i++)ys.push_back(read());
    for(bool first:{true,false}){
        int w=first?40:44;
        vector<Index> db(4);
        for(int lang=0;lang<2;lang++)for(int r=0;r<50;r++){
            Seq s=read();
            for(int i=0;i+w<=int(s.size());i++)for(int mark:{0,1}){
                Seq t(s.begin()+i,s.begin()+i+w);
                if(mark){
                    if(first){
                        for(int j=1;j<w;j++)if(t[j-1]/4==t[j]/4)t[j]=0;
                    }else{
                        for(int j=0;j<w-1;j++){
                            if(t[j]/4==t[j+1]/4)t[++j]=0;
                        }
                    }
                }
                db[2*lang+mark].insert(pattern(t,w,first));
            }
        }
        for(auto &m:db)cout<<m.size()<<" ";
        cout<<endl;
        for(int h=0;h<9;h++){
            Search z(ys,h,w,db);
            if(first)z.replay(0,0);else z.visit(0,0,z.banned);
            z.dump();
        }
    }
}
#endif
