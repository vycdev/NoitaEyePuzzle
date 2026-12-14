#define W675_LIBRARY
#include "walk.cpp"
#include <bitset>

struct Held{
    Deck S,inverse,forward[83];
    int h,law;
    // Replay on a physical deck. Put r at S(h) before the shuffle or
    // find its new location after shuffling and bring that location to h.
    void move(Deck &d,int r)const{
        int src=law%2?r:find(S.begin(),S.end(),r)-S.begin();
        int dst=law%2?S[h]:h;
        auto operate=[&](){
            if(law<2)rotate(d.begin(),d.begin()+(src-dst+83)%83,d.end());
            else swap(d[src],d[dst]);
        };
        if(law%2)operate();
        Deck before=d;
        for(int j=0;j<83;++j)d[j]=before[S[j]];
        if(!(law%2))operate();
    }
    void prep(){
        for(int r=0;r<83;++r){
            int a=(law&1)?S[h]:h;
            int b=(law&1)?r:inverse[r];
            for(int old=0;old<83;++old){
                int j=(law&1)?old:inverse[old];
                if(law<2)j=(j+a-b+83)%83;
                else j=j==a?b:j==b?a:j;
                forward[r][old]=(law&1)?inverse[j]:j;
            }
            assert(forward[r][r]==h);
        }
    }
};
struct Tally{
    int depth=0,distinct=0,en=0,fi=0;
    U check=0;
};
Tally trace(const Held &t,const Msg &m,bool physical){
    Deck d=physical?m.initial:m.pos;
    Tally o;
    bitset<83> used;
    for(int c:m.ct){
        int r=physical?find(d.begin(),d.end(),c)-d.begin():d[c];
        o.check=o.check*83+r;
        if(!used[r]){
            if(o.distinct==30)break;
            used.set(r);o.distinct++;
        }
        int rank=r-(r>t.h);
        if(r!=t.h&&o.en==o.depth&&rank<27)o.en++;
        if(r!=t.h&&o.fi==o.depth&&rank<30)o.fi++;
        o.depth++;
        if(physical){
            t.move(d,r);
            assert(d[t.h]==c);
        }else{
            for(auto &x:d)x=t.forward[r][x];
            assert(d[c]==t.h);
        }
    }
    return o;
}
struct Report{
    U frames=0,trials=0,pass27=0,pass30=0,lit27=0,lit30=0,steps=0,check=0;
    int best=-1,max27=0,max30=0,h=0,which=0;
    string tag;
    void add(Tally z,int n,int i,const string &id,int slot){
        trials++;
        frames+=i%9==8;
        steps+=z.depth;
        pass30+=z.depth==n;pass27+=z.depth==n&&z.distinct<=27;
        lit27+=z.en==n;lit30+=z.fi==n;
        check=check*1000003+z.check;
        max27=max(max27,z.en);max30=max(max30,z.fi);
        if(z.depth>best){best=z.depth;tag=id;h=slot;which=i;}
    }
    void print(string mode)const{
        cout<<mode;
        for(U x:{frames,trials,pass27,pass30,lit27,lit30,steps,check})cout<<" "<<x;
        cout<<" "<<max27<<" "<<max30<<" "<<best<<" "<<tag<<" "<<h<<" "<<which<<"\n";
    }
};
void controls(const Held &t,const Deck &D){
    for(int count:{27,30,31}){
        Deck d=D;
        Word ct;
        for(int j=0;j<98;++j){
            int r=j%count;r+=r>=t.h;
            ct.push_back(d[r]);
            t.move(d,r);
            assert(d[t.h]==ct.back());
        }
        Msg m(D,ct);
        for(bool phys:{false,true}){
            auto z=trace(t,m,phys);
            assert(z.depth==(count==31?30:98)&&z.distinct==min(count,30));
            assert(z.en==(count==27?98:27)&&z.fi==(count==31?30:98));
        }
    }
}
int main(int argc,char **argv){
    assert(argc==3);
    auto start=chrono::steady_clock::now();
    bool phys=string(argv[2])=="physical";
    ifstream in(argv[1]);
    auto card=[&](){int x;in>>x;assert(in&&x>=0&&x<83);return Card(x);};
    Deck I,D;
    iota(I.begin(),I.end(),0);
    for(auto &x:D)x=card();
    vector<Word> obs;
    for(int i=0;i<9;++i){
        int n;in>>n; Word ct(n);for(auto &v:ct)v=card();
        assert(ct.front()==D[74+i]);
        obs.push_back(ct);
    }
    vector<Msg> messages;
    for(auto base:{D,I})for(int frame=0;frame<4;++frame)for(auto ct:obs){
        Deck d=base;
        auto p=find(d.begin(),d.end(),ct[0]);
        if(frame==2)iter_swap(d.begin(),p);
        if(frame==3)rotate(d.begin(),p,d.end());
        if(frame!=1)ct.erase(ct.begin());
        messages.emplace_back(d,ct);
    }
    string tag;
    int mode,n,empty,num=0,pairs=0;
    Held t;
    Report out[4];
    string labels[]={"S_cut","cut_S","S_swap","swap_S"};
    while(in>>tag>>mode>>n>>empty){
        assert(!mode&&n==1&&!empty);
        for(auto &v:t.S)v=card();
        Deck z=t.S;sort(z.begin(),z.end());assert(z==I);
        for(int j=0;j<83;++j)t.inverse[t.S[j]]=j;
        for(int law=0;law<4;++law){
            t.law=law;
            for(int h=0;h<83;++h){
                t.h=h;t.prep();
                for(int r=0;r<83;++r){
                    Deck d=I;
                    t.move(d,r);
                    assert(d[h]==r);
                    for(int j=0;j<83;j++)assert(t.forward[r][d[j]]==j);
                    pairs++;
                }
                if(h==(num+law)%83)controls(t,D);
                for(int i=0;i<(int)messages.size();++i){
                    auto &m=messages[i];
                    auto v=trace(t,m,phys);
                    out[law].add(v,m.ct.size(),i,tag,h);
                    if(v.fi==(int)m.ct.size()){
                        Deck d=m.initial;
                        cerr<<"FULL "<<tag<<" "<<h<<" "<<law<<" "<<i<<" ";
                        for(int c:m.ct){
                            int r=find(d.begin(),d.end(),c)-d.begin();
                            cerr<<(r-(r>h))<<",";
                            t.move(d,r);assert(d[h]==c);
                        }
                        cerr<<"\n";return 3;
                    }
                }
            }
        }
        num++;
    }
    assert(in.eof()&&num==324);
    cout<<"group settings trials pass27 pass30 literal27 literal30 valid_steps checksum max27 max30 best tag hold index\n";
    for(int i=0;i<4;i++)out[i].print(labels[i]);
    cerr<<"plants "<<12*num<<" sitechecks "<<pairs<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
}
