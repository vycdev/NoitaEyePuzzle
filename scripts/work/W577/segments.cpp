// Enumerate exact within-word segmentations. 5-bit digits are one-based,
// so packed patterns are injective including their lengths (at most 125 bits).
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using P = unsigned __int128;
struct Key {
    P l,r;
    bool operator==(const Key &v) const {return l==v.l && r==v.r;}
};
struct Hash {
    size_t operator()(const Key &v) const {
        uint64_t a = uint64_t(v.l) ^ uint64_t(v.l>>64)*0xa1a3e85d;
        uint64_t b = uint64_t(v.r) ^ uint64_t(v.r>>64)*0x1534e3db;
        return (a^(b*0x9e3779b97f4a7c15ULL)) * 0x85ebca77;
    }
};
template<class T> using Dict=unordered_map<Key,T,Hash>;
using Panel=array<vector<int>,9>;
struct Stat {
    long long settings=0,locations=0,repeated=0,multi=0;
    int longest=0, evidence=-1;
    void add(int n,int rep,bool big,long long ways=1){
        settings+=ways;
        if(rep) repeated+=ways;
        if(big) multi+=ways;
        longest=max(longest,n);
        evidence=max(evidence,rep);
    }
    void merge(const Stat &z){
        settings+=z.settings; repeated+=z.repeated; multi+=z.multi;
        longest=max(longest,z.longest); evidence=max(evidence,z.evidence);
    }
    void show() const {
        cout<<" "<<settings<<" "<<locations<<" "<<repeated<<" "<<multi<<" "<<longest<<" "<<evidence;
    }
};
struct Cells {
    Stat all,by[9];
    void add(int n,int rep,bool big,int width,int ways){
        all.add(n,rep,big,ways);
        by[width].add(n,rep,big,ways);
    }
    void merge(const Cells& z) {
        all.merge(z.all);
        for(int w=1;w<=8;w++)by[w].merge(z.by[w]);
    }
    void show(int id) const {
        cout<<id; all.show();
        for(int i=1;i<=8;i++)by[i].show();
        cout<<endl;
    }
};
struct Wire {int count=0;};
Dict<Wire> build(const Panel &panels){
    Dict<Wire> table;
    for(int j=0;j<9;j++){
        const auto &x=panels[j];
        int len=x.size();
        for(int i=1;i<len;i++){
            int seen[83]={},d=0;
            P l=0;
            for(int t=1;t<=25 && i+t<=len;t++){
                int c=x[i+t-1];
                if(!seen[c])seen[c]=++d;
                l=(l<<5)|seen[c];
                for(int a=0;a<2;a++){
                    int n=t-3*a;
                    if(n<4||n>22)continue;
                    for(int g=0;g<3;g++){
                        if(g==2 && (i+t!=len||j==8))continue;
                        const auto &y=panels[j+(g==2)];
                        int h=g==2?1:i+t+g;
                        if(h+n>int(y.size()))continue;
                        P r=0;
                        int used[83]={},k=0;
                        for(int m=1;m<=n+3 && h+m<=int(y.size());m++){
                            int u=y[h+m-1];
                            if(!used[u])used[u]=++k;
                            r=(r<<5)|used[u];
                            if(m==t && a && t<=22)continue;
                            if(m==n||m==n+3)table[{l,r}].count++;
                        }
                    }
                }
            }
        }
    }
    return table;
}
// Lengths alone determine a,b except if both equal, in which case
// the same pair can be the spaced n-3 or the plain n. Count physical
// locations as (panel, start, lengths, separator), once across modes/splits.
struct Source {
    int id[22][9]={},stop[22]={},seq[22],length[22],initial[22];
    int mark[1024]={},digit[1024]={},generation=0;
    struct Signature {P p;int rep;bool multi;};
    Source(string line){
        assert(line.size()==22);
        map<string,int> ids;
        for(int i=0;i<22;i++){
            int end=i<5?5:i<10?10:i<18?18:22;
            stop[i]=end;
            for(int k=1;k<=end-i;k++){
                string word=line.substr(i,k);
                if(!ids.count(word))ids[word]=int(ids.size())+1;
                id[i][k]=ids[word];
            }
        }
    }
    Signature encode(int n,int mode,int space){
        int rep=0,distinct=0,last=-1,flag=0;
        bool multi=false;
        P p=0;
        ++generation;
        int sp=0;
        for(int i=0;i<n;i++){
            if(space && initial[i] && i){
                if(!sp)sp=++distinct;
                p=(p<<5)|sp;
                last=-1;
            }
            int base=seq[i]*4+2*(mode&initial[i]);
            flag=(base==last)?1-flag:0;
            last=base;
            int c=base+flag;
            if(mark[c]!=generation){
                digit[c]=++distinct;
                mark[c]=generation;
            }else{
                rep++;
                multi|=length[i]>1;
            }
            p=(p<<5)|digit[c];
        }
        return {p,rep,multi};
    }
    template<class F> void visit(int i,int n,int w,F &emit){
        if(i==22){
            for(int m=0;m<2;m++){
                Signature sig[2]={encode(n,m,0),encode(n,m,1)};
                for(auto &a:sig)for(auto &b:sig)
                    emit(Key{a.p,b.p},n,min(a.rep,b.rep),a.multi&&b.multi,w);
            }
            return;
        }
        initial[n]=i==0||i==5||i==10||i==18;
        for(int k=1;k<=stop[i]-i;k++){
            seq[n]=id[i][k];
            length[n]=k;
            visit(i+k,n+1,max(w,k),emit);
        }
    }
};
Panel readpanel(){
    Panel p;
    for(auto &x:p){
        int n;cin>>n;
        x.resize(n);
        for(int &v:x)cin>>v;
    }
    assert(cin);
    return p;
}
int main(){
    string base;
    cin>>base;
    Source line(base);
    Dict<Cells> catalog;
    long long visits=0;
    auto save=[&](Key key,int n,int r,bool b,int w){
        ++visits; catalog[key].add(n,r,b,w,1);
    };
    line.visit(0,0,0,save);
    assert(visits==8*262144);
    auto wires=build(readpanel());
    auto countwire=[&](const Dict<Wire>& set){
        Cells s;
        for(auto &v:set){
            auto it=catalog.find(v.first);
            if(it==catalog.end())continue;
            for(int i=0;i<v.second.count;i++)s.merge(it->second);
            s.all.locations+=v.second.count;
            for(int w=1;w<=8;w++)if(it->second.by[w].settings)s.by[w].locations+=v.second.count;
        }
        return s;
    };
    countwire(wires).show(-1);
    int id;
    while(cin>>id){
        if(id>=0) countwire(build(readpanel())).show(id);
        else{
            string s;cin>>s;
            Source src(s);
            Cells answer;
            Dict<int> seen;
            auto emit=[&](Key k,int n,int r,bool b,int w){
                auto it=wires.find(k);
                if(it==wires.end())return;
                int count=it->second.count;
                int &mask=seen[k];
                if(!mask)answer.all.locations+=count;
                if(!(mask&(1<<w)))answer.by[w].locations+=count;
                mask|=1<<w;
                answer.add(n,r,b,w,count);
            };
            src.visit(0,0,0,emit);
            answer.show(id);
        }
    }
}
