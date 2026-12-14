// Known rows only. Two traversals: transport the next observed label, or
// physically update the whole deck and test each letter against that deck.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
using Card = uint8_t;
using Deck = array<Card,83>;
using Word = vector<Card>;
using Path = array<Card,160>;
using U = uint64_t;
struct Msg {
    Deck initial, pos;
    Word ct;
    Msg(Deck deck,Word text):initial(deck),ct(text){
        for(int i=0;i<83;++i)pos[deck[i]]=i;
        assert(ct.size()<160);
    }
};
struct Count {
    int depth=0, nodes=0, forks=0, extra=0, full=0, capped=0;
};
struct Key {
    int n;
    Deck q[30], inv[30];
    int read[30];
    uint32_t mask[83];
    bool after;
    void prep(){
        for(int a=0;a<n;a++){
            auto z=q[a];
            sort(z.begin(),z.end());
            for(int j=0;j<83;++j){
                assert(z[j]==j);
                inv[a][q[a][j]]=j;
            }
        }
    }
    void sites(const Word &r,bool late){
        after=late;
        fill(mask,mask+83,0u);
        for(int a=0;a<n;++a){
            read[a]=r[a];
            mask[late?q[a][read[a]]:read[a]]|=1u<<a;
        }
    }
    Word encode(Deck d,const Word &path)const{
        Word ans;
        for(int a:path){
            Deck next;
            for(int j=0;j<83;++j)next[inv[a][j]]=d[j];
            ans.push_back((after?next:d)[read[a]]);
            d=next;
        }
        return ans;
    }
};
struct Traversal {
    const Key &k;
    const Msg &m;
    Count v;
    Path u;
    vector<Word> complete;
    Traversal(const Key &key,const Msg &msg):k(key),m(msg){}
    bool stop(int i){
        v.depth=max(i,v.depth);
        if(i==int(m.ct.size())){
            v.full++;
            complete.emplace_back(u.begin(),u.begin()+i);
            return true;
        }
        if(v.nodes==100000){v.capped=1;return true;}
        v.nodes++;
        return false;
    }
    void transport(int i){
        if(stop(i))return;
        int r=m.pos[m.ct[i]];
        for(int j=0;j<i;++j)r=k.inv[u[j]][r];
        uint32_t options=k.mask[r];
        if(options&(options-1)){
            v.forks++;
            v.extra+=__builtin_popcount(options)-1;
        }
        while(options&&!v.capped){
            u[i]=__builtin_ctz(options);
            options&=options-1;
            transport(i+1);
        }
    }
    void physical(int i,const Deck &d){
        if(stop(i))return;
        int count=0;
        for(int a=0;a<k.n&&!v.capped;a++){
            int r=k.read[a];
            if((k.after?d[k.q[a][r]]:d[r])!=m.ct[i])continue;
            count++;
            Deck next;
            for(int j=0;j<83;++j)next[j]=d[k.q[a][j]];
            u[i]=a;
            physical(i+1,next);
        }
        if(count>1){v.forks++;v.extra+=count-1;}
    }
    Count operator()(bool replay){
        if(replay)physical(0,m.initial);
        else transport(0);
        for(auto &p:complete)assert(k.encode(m.initial,p)==m.ct);
        return v;
    }
};
struct Summary {
    U settings=0,trials=0,nodes=0,forks=0,ambiguous=0,extra=0,full=0,multiple=0,caps=0;
    U check=0;
    U hist[161]={};
    int best=-1,joint=-1,which=-1,rs=-1,step=-1;
    string tag;
    void add(const Count &v,int i,const string &label,int x,int y){
        trials++;
        nodes+=v.nodes; forks+=v.forks; ambiguous+=v.forks>0; extra+=v.extra;
        full+=v.full; multiple+=v.full>1; caps+=v.capped; hist[v.depth]++;
        if(v.depth>best){best=v.depth;which=i;tag=label;rs=x;step=y;}
        check=check*1000000007ULL+v.depth+U(v.nodes)*173+U(v.forks)*100000019+U(v.extra)*100000000003ULL;
    }
    void report(const string &name)const{
        cout<<name<<" "<<settings<<" "<<trials<<" "<<nodes<<" "<<ambiguous<<" "<<forks<<" "<<extra<<" "<<full<<" "<<multiple<<" "<<caps<<" "<<best<<" "<<joint<<" "<<check<<" "<<tag<<" "<<rs<<" "<<step<<" "<<which<<" ";
        for(int i=0;i<=best;++i)cout<<(i?",":"")<<hist[i];
        cout<<"\n";
    }
};
#ifndef W675_LIBRARY
vector<Msg> packet;
map<string,Summary> stats;
bool replay=false;
void apply(Key &k,Summary &s,const Word &sites,bool late,const string &tag,int x,int y){
    k.sites(sites,late);
    int floor=160;
    for(int i=0;i<int(packet.size());++i){
        Traversal decoder(k,packet[i]);
        Count v=decoder(replay);
        s.add(v,i,tag,x,y);
        floor=min(floor,v.depth);
        if(v.full){
            for(auto &p:decoder.complete){
                cerr<<"FULL "<<tag<<" "<<x<<" "<<y<<" "<<late<<" "<<i<<" ";
                for(int a:p)cerr<<a<<",";
                cerr<<"\n";
            }
            exit(3);
        }
        if(i%9==8){
            s.joint=max(s.joint,floor);
            floor=160;
            s.settings++;
        }
    }
}
int controls(Key &k,const Deck &d,const Word &r,bool late,int m){
    k.sites(r,late);
    Word pt;
    for(int i=0;i<98;++i)pt.push_back((11*i+5+i/k.n)%k.n);
    Msg msg(d,k.encode(d,pt));
    Traversal fast(k,msg),slow(k,msg);
    auto a=fast(false),b=slow(true);
    assert(!a.capped&&!b.capped&&a.nodes==b.nodes&&a.forks==b.forks&&a.extra==b.extra);
    assert(fast.complete==slow.complete&&find(fast.complete.begin(),fast.complete.end(),pt)!=fast.complete.end());
    int v=0;
    while(k.mask[v])v++;
    msg.ct[0]=d[v];
    assert(Traversal(k,msg)(false).depth==0&&Traversal(k,msg)(true).depth==0);
    if(m==2)assert(a.forks);
    return a.forks&&a.full==1;
}
#ifndef W675_NO_MAIN
int main(int argc,char**argv){
    assert(argc==3);
    replay=string(argv[2])=="physical";
    ifstream in(argv[1]);
    assert(in.good());
    auto start=chrono::steady_clock::now();
    auto card=[&](){int x;in>>x;assert(in&&x>=0&&x<83);return Card(x);};
    Deck D,I;
    iota(I.begin(),I.end(),0);
    for(auto &v:D)v=card();
    vector<Word> obs;
    for(int i=0;i<9;++i){
        int n;in>>n;
        Word text(n);for(auto &v:text)v=card();
        assert(text[0]==D[74+i]);
        obs.push_back(text);
    }
    for(auto initial:{D,I})for(int f=0;f<4;++f)for(auto ct:obs){
        Deck d=initial;
        auto p=find(d.begin(),d.end(),ct[0]);
        if(f==2)iter_swap(d.begin(),p);
        if(f==3)rotate(d.begin(),p,d.end());
        if(f!=1)ct.erase(ct.begin());
        packet.emplace_back(d,ct);
    }
    string tag;
    int m,n,nr,plants=0,resolved=0;
    while(in>>tag>>m>>n>>nr){
        assert(n>0&&n<=30);
        Key k;
        k.n=n;
        for(int a=0;a<n;++a)for(auto &v:k.q[a])v=card();
        k.prep();
        vector<Word> readers(nr,Word(n));
        for(auto &r:readers)for(auto &v:r)v=card();
        for(int late=0;late<2;++late){
            if(m<2&&late!=m)continue;
            string suffix=late?"_after":"_before";
            string group=tag.substr(tag.rfind('_')+1);
            if(m==2){
                Word r(n);
                for(int step=0;step<83;step++){
                    auto &s=stats[group+(step?"_strided":"_fixed")+suffix];
                    for(int offset=0;offset<83;offset++){
                        for(int a=0;a<n;a++)r[a]=(offset+step*a)%83;
                        if(offset==37&&(step==0||step==53)){
                            resolved+=controls(k,D,r,late,(!step&&!late)?2:0);
                            ++plants;
                        }
                        apply(k,s,r,late,tag,offset,step);
                    }
                }
            }
            auto &s=stats[(m==2?group+"_frequency":group)+suffix];
            for(int i=0;i<nr;++i){
                if(!i){resolved+=controls(k,D,readers[i],late,0);plants++;}
                apply(k,s,readers[i],late,tag,i,-1);
            }
        }
    }
    assert(in.eof()&&plants);
    cout<<"group settings trials nodes ambiguous forks extra paths multiple caps best joint checksum tag offset_or_input_index stride trial_index histogram\n";
    for(auto &p:stats)p.second.report(p.first);
    cerr<<"plants "<<plants<<" resolved "<<resolved<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
}
#endif
#endif
