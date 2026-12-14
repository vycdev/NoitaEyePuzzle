// Necessary condition over the entire given table. Never assign letter names.
#include <algorithm>
#include <array>
#include <cassert>
#include <bitset>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using U=uint64_t;
using Deck=array<unsigned char,83>;
using Word=vector<unsigned char>;
struct Context{
    Deck d,inv;
    Word ct;
    Context(Deck start,Word cipher):d(start),ct(cipher){
        for(int i=0;i<83;i++)inv[d[i]]=i;
    }
};
struct Table{
    Deck q[83],move[83];
    int n=83,limit=30;
    int slot[83],cnt[83],row[83][83],forward[83];
    bool after;
    void prep(){
        for(int a=0;a<n;a++){
            auto z=q[a];
            sort(z.begin(),z.end());
            for(int j=0;j<83;++j){
                assert(z[j]==j);
                move[a][q[a][j]]=j;
            }
        }
    }
    void read(int offset,int stride,bool late){
        after=late;
        fill(cnt,cnt+83,0);
        int r=offset;
        for(int a=0;a<n;a++){
            forward[a]=r;
            r=(r+stride)%83;
            int p=(offset+a*stride)%83;
            slot[a]=late?q[a][p]:p;
            row[slot[a]][cnt[slot[a]]++]=a;
        }
    }
    Word encode(Deck d,const Word &u)const{
        Word ans;
        for(int a:u){
            Deck next;
            for(int j=0;j<83;j++)next[move[a][j]]=d[j];
            ans.push_back((after?next:d)[forward[a]]);
            d=next;
        }
        return ans;
    }
};
struct Result{
    int nodes=0,dead=0,wide=0,forks=0,extra=0,best=0,cap=0,full=0,small=0;
    bool stop(const Table &t,const Context &m,int i,int count){
        best=max(best,i);
        if(i==(int)m.ct.size()){
            full++;
            small+=count<=t.limit-3;
            return true;
        }
        if(nodes==100000){cap=1;return true;}
        nodes++;
        return false;
    }
    void choices(int count){
        if(!count)dead++;
        if(count>1){forks++;extra+=count-1;}
    }
    U checksum()const{
        U h=0;
        for(int v:{nodes,dead,wide,forks,extra,best,cap,full,small})h=1000003*h+v;
        return h;
    }
};
// Fast version: carry positions of only labels queried in the suffix.
struct Positions:Result{
    const Table &t;
    const Context &m;
    unsigned char positions[150][150];
    Positions(const Table &a,const Context &b):t(a),m(b){
        assert(m.ct.size()<150);
        for(int j=0;j<(int)m.ct.size();j++)positions[0][j]=m.inv[m.ct[j]];
    }
    void go(int i,bitset<83> used={},int count=0){
        if(stop(t,m,i,count))return;
        int r=positions[i][i];
        choices(t.cnt[r]);
        for(int k=0;k<t.cnt[r]&&!cap;k++){
            int a=t.row[r][k];
            int nxt=count+!used.test(a);
            if(nxt>t.limit){wide++;continue;}
            for(int j=i+1;j<(int)m.ct.size();j++)
                positions[i+1][j]=t.move[a][positions[i][j]];
            auto seen=used;
            go(i+1,seen.set(a),nxt);
        }
    }
};
// Independent physical approach: references per action, direct read on deck.
struct Physical:Result{
    const Table &t;
    const Context &m;
    int refs[83]={};
    Physical(const Table &a,const Context &b):t(a),m(b){}
    void go(int i,const Deck &d,int count=0){
        if(stop(t,m,i,count))return;
        int n=0;
        for(int a=0;a<t.n;a++){
            int r=t.forward[a];
            if((t.after?d[t.q[a][r]]:d[r])!=m.ct[i])continue;
            n++;
            if(cap)continue;
            if(count==t.limit&&!refs[a]){wide++;continue;}
            Deck e;
            for(int j=0;j<83;++j)e[j]=d[t.q[a][j]];
            ++refs[a];
            go(i+1,e,count+(refs[a]==1));
            --refs[a];
        }
        choices(n);
    }
};
Result run(const Table &t,const Context &m,bool physical){
    if(physical){Physical a(t,m);a.go(0,m.d);return a;}
    Positions b(t,m);b.go(0);return b;
}
struct Summary{
    U trials=0,sets=0,nodes=0,dead=0,wide=0,amb=0,forks=0,extra=0,full=0,small=0,
      caps=0,alive30=0,alive27=0,all30=0,all27=0,check=0,pruned=0;
    int best=-1,joint=0,ofs=0,step=0,which=0,worst=0;
    U hist[150]={};
    string tag;
    void add(const Table &t,const vector<Context> &obs,bool replay,const string &label,int offset,int stride){
        int minbest=150,c30=0,c27=0;
        for(int i=0;i<(int)obs.size();++i){
            auto v=run(t,obs[i],replay);
            assert(v.cap||v.dead+v.wide+v.full==1+v.extra);
            trials++; nodes+=v.nodes;dead+=v.dead;wide+=v.wide;amb+=bool(v.forks);
            forks+=v.forks;extra+=v.extra;caps+=v.cap;full+=v.full;small+=v.small;
            alive30+=bool(v.full);alive27+=bool(v.small);pruned+=bool(v.wide);
            c30+=bool(v.full);c27+=bool(v.small);
            worst=max(worst,v.nodes);
            if(v.best>best){best=v.best;which=i;ofs=offset;step=stride;tag=label;}
            minbest=min(minbest,v.best);
            hist[v.best]++;
            check=check*1000000007+v.checksum();
            if(i%9==8){
                joint=max(joint,minbest);all30+=c30==9;all27+=c27==9;
                sets++;c30=c27=0;minbest=150;
            }
        }
    }
    void report(const string &name)const{
        cout<<name;
        for(U x:{sets,trials,nodes,dead,wide,pruned,amb,forks,extra,caps,full,small,alive30,alive27,all30,all27,check})
            cout<<" "<<x;
        cout<<" "<<worst<<" "<<best<<" "<<joint<<" "<<tag<<" "<<ofs<<" "<<step<<" "<<which<<" ";
        for(int j=0;j<=best;j++)cout<<(j?",":"")<<hist[j];
        cout<<"\n";
    }
};
void toy(const Deck &identity){
    Table t;
    t.n=4;t.limit=2;
    int first[4][4]={{0,1,3,2},{0,2,1,3},{1,0,2,3},{2,3,0,1}};
    for(int a=0;a<4;a++){
        t.q[a]=identity;
        copy(first[a],first[a]+4,t.q[a].begin());
    }
    t.prep();
    for(int late:{0,1})for(int stride:{0,1}){
        t.read(0,stride,late);
        map<Word,int> legal;
        vector<Word> words;
        for(int k=0;k<1024;++k){
            Word pt;
            bitset<4> used;
            for(int j=0;j<5;++j){int a=(k>>(2*j))&3;pt.push_back(a);used.set(a);}
            if(used.count()<=2)legal[t.encode(identity,pt)]++;
            words.push_back(pt);
        }
        for(auto &ct:words){
            Context msg(identity,ct);
            auto v=run(t,msg,false);
            assert(v.full==legal[ct]&&!v.cap&&v.checksum()==run(t,msg,true).checksum());
        }
    }
}
int main(int argc,char **argv){
    assert(argc==3);
    auto begin=chrono::steady_clock::now();
    ifstream in(argv[1]);
    bool replay=string(argv[2])=="physical";
    auto card=[&](){int x;in>>x;assert(in&&x>=0&&x<83);return x;};
    Deck I,D;
    iota(I.begin(),I.end(),0);
    toy(I);
    for(auto &v:D)v=card();
    vector<Word> obs;
    for(int i=0;i<9;++i){
        int n;in>>n; Word ct(n);for(auto &v:ct)v=card();
        assert(ct.front()==D[74+i]);
        obs.push_back(ct);
    }
    vector<Context> frames;
    for(auto d:{D,I})for(int frame=0;frame<4;++frame)for(auto ct:obs){
        Deck init=d;
        int j=find(init.begin(),init.end(),ct[0])-init.begin();
        if(frame==2)swap(init[0],init[j]);
        if(frame==3)for(int a=0;a<83;++a)init[a]=d[(a+j)%83];
        if(frame!=1)ct.erase(ct.begin());
        frames.emplace_back(init,ct);
    }
    map<string,Summary> results;
    string tag;
    int mode,n,empty,num=0,plants=0,over=0;
    while(in>>tag>>mode>>n>>empty){
        assert(mode==0&&n==83&&empty==0);
        Table t;
        for(auto &q:t.q)for(auto &v:q)v=card();
        t.prep();
        for(int late:{0,1})for(int step:{0,23}){
            t.read(17,step,late);
            for(int count:{27,30,31}){
                if(count==31&&(late||!step))continue;
                Word pt;
                for(int i=0;i<98;++i)pt.push_back((19+37*(i%count))%83);
                Context msg(D,t.encode(D,pt));
                auto a=run(t,msg,false),b=run(t,msg,true);
                if(a.cap||b.cap){
                    cerr<<"synthetic "<<tag<<" "<<late<<" "<<step<<" "<<count<<" "<<a.nodes<<" "<<b.nodes<<" "<<a.full<<" "<<b.full<<"\n";
                    assert(!late&&!step&&a.cap&&b.cap&&a.checksum()==b.checksum());
                    Table shifted=t;
                    shifted.read(17,0,true);
                    assert(msg.ct.front()==D[17]);
                    Context shortmsg(D,Word(msg.ct.begin()+1,msg.ct.end()));
                    auto x=run(shifted,shortmsg,false),y=run(shifted,shortmsg,true);
                    assert(!x.cap&&x.full&&x.checksum()==y.checksum());
                    if(count==27)assert(x.small);
                    continue;
                }
                assert(a.checksum()==b.checksum());
                if(count==31){assert(a.wide==1&&!a.full&&a.best==30);over++;}
                else{
                    assert(a.full>0&&(count!=27||a.small>0));
                    if(!late&&step&&count==30)assert(!a.small);
                    plants++;
                }
            }
        }
        if(string(argv[2])=="controls"){num++;continue;}
        int strides=tag.find("continue_")==0?83:1;
        string modeName=tag.substr(tag.find('_')+1);
        for(int late:{0,1})for(int step=0;step<strides;step++){
            auto &s=results[modeName+(step?"_strided":"_fixed")+(late?"_after":"_before")];
            for(int offset=0;offset<83;offset++){
                t.read(offset,step,late);
                s.add(t,frames,replay,tag,offset,step);
            }
        }
        num++;
    }
    assert(in.eof()&&num==68);
    cout<<"group settings trials nodes dead too_wide trials_pruned ambiguous forks extra caps paths30 paths27 viable30 viable27 joint30 joint27 checksum worst_nodes best joint tag start stride index histogram\n";
    for(auto &kv:results)kv.second.report(kv.first);
    cerr<<"toy 4096 plants "<<plants<<" too_wide "<<over<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<"\n";
}
