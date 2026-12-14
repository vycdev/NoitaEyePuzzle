// Anonymous two-character burst test. No cipher or source chart is constructed.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Line=vector<int>;
using Key=unsigned __int128;
using Mask=uint64_t;
using Count=int64_t;
constexpr int K=48,A=23,N=83;
constexpr Mask ALL=(Mask(1)<<K)-1;
constexpr Key LIMIT=(Key(1)<<(5*A))-1;
struct Counts {
    Count total=0,candidates=0,one=0,two=0;
};
int get(){
    int n;
    cin>>n;
    assert(cin);
    return n;
}
Line read_line(){
    Line v(get());
    for(int &x:v) x=get();
    return v;
}

// Five bits for each previous distance. Backward traversal gives next distances.
vector<Key> rolling(const Line &s,bool rev){
    const int n=s.size();
    vector<Key> out(n-A+1);
    Line last(N,-1),next(n,n);
    Key word=0;
    for(int t=0;t<n;t++){
        int x=s[rev?n-1-t:t];
        int prev=last[x];
        if(prev>=0) next[prev]=t;
        last[x]=t;
        word=(word<<5)&LIMIT;
        if(prev>=0 && t-prev<A) word|=t-prev;
        if(t>=A && next[t-A]<t)
            word&=~(Key(31)<<(5*(t-next[t-A])));
        if(t+1>=A) out[rev?n-1-t:t-A+1]=word;
    }
    return out;
}

vector<Mask> later(const Line &s){
    int n=s.size();
    Line next(N,n);
    vector<Mask> rows(n,0);
    for(int t=n-1;t>=0;t--){
        int j=next[s[t]];
        if(j<n && j-t<K) rows[t]=(1|rows[j])<<(j-t);
        next[s[t]]=t;
    }
    return rows;
}

// The dictionaries assign the same id to equivalent anchors in either direction.
struct Dict {
    static constexpr int M=4096;
    array<vector<pair<Key,int>>,M> store;
    static int hash(Key x){
        uint64_t z=(uint64_t(x)^(uint64_t(x>>64)*0xa0761d6478bd642fULL));
        return (z*0x9e3779b97f4a7c15ULL)>>52;
    }
    int find(Key x) const {
        for(auto [k,id]:store[hash(x)]) if(k==x) return id;
        return -1;
    }
    void add(Key key,int id){store[hash(key)].emplace_back(key,id);}
};

struct Window {
    array<int,K> row;
    array<Mask,K> later;
    int first;
};
struct Index {
    Dict prev,next;
    vector<Window> eyes;
    vector<array<Line,2>> members;

    int insert(const Window& e,int offset){
        Key p=0,q=0;
        for(int i=0;i<A;i++){
            int left=offset+i,right=offset+A-1-i;
            int x=0,y=0;
            for(int j=1;j<=i;j++){
                if(!x && e.row[left-j]==e.row[left]) x=j;
                if(!y && e.row[right+j]==e.row[right]) y=j;
            }
            p=(p<<5)|x;
            q=(q<<5)|y;
        }
        int id=prev.find(p);
        assert(next.find(q)==id);
        if(id<0){
            id=members.size();
            members.emplace_back();
            prev.add(p,id);
            next.add(q,id);
        }
        members[id][offset?1:0].push_back(eyes.size());
        return id;
    }

    void add(const Line& line){
        for(int u=0;u+K<=int(line.size());u++){
            Window e{};
            for(int i=0;i<K;i++){
                e.row[i]=line[u+i];
                for(int j=i+1;j<K;j++)
                    if(line[u+i]==line[u+j]) e.later[i]|=Mask(1)<<(j-i);
            }
            e.first=insert(e,0);
            insert(e,K-A);
            eyes.push_back(e);
        }
    }

    static void test(const Window& e,const Mask *rows,const int *s,Counts& counts){
        counts.candidates++;
        Mask one=ALL,two=ALL>>1;
        // A single edge limits a two-position repair to at most four starts.
        // Keep a separate explicit list and eliminate each start using direct rank checks.
        int starts[4],n=-1;
        for(int i=0;i<K-1;i++){
            Mask diff=(rows[i]^e.later[i])&(ALL>>i);
            while(diff){
                int j=i+__builtin_ctzll(diff);
                diff&=diff-1;
                assert((s[i]==s[j])!=(e.row[i]==e.row[j]));
                Mask edge=(Mask(1)<<i)|(Mask(1)<<j);
                one&=edge;
                two&=edge|(edge>>1);
                if(n<0){
                    n=0;
                    for(int t:{i-1,i,j-1,j})
                        if(t>=0 && t<K-1) starts[n++]=t;
                }else{
                    int kept=0;
                    for(int k=0;k<n;k++){
                        int t=starts[k];
                        if(t==i || t+1==i || t==j || t+1==j) starts[kept++]=t;
                    }
                    n=kept;
                }
                if(!two){
                    assert(n==0 && !one);
                    return;
                }
            }
        }
        // Every possible surviving deletion checked without bit masks.
        for(int size=1;size<=2;size++){
            Mask valid=0;
            for(int t=0;t<=K-size;t++){
                bool ok=true;
                for(int i=0;ok && i<K;i++) if(i<t || i>=t+size){
                    for(int j=0;j<i;j++) if(j<t || j>=t+size)
                        if((s[i]==s[j])!=(e.row[i]==e.row[j])){
                            ok=false;
                            break;
                        }
                }
                if(ok) valid|=Mask(1)<<t;
            }
            assert(valid==(size==1?one:two));
        }
        counts.one+=one!=0;
        counts.two++;
    }

    void scan(const Line& a,const Line& b,Counts& counts) const {
        auto p=rolling(a,false),q=rolling(b,true);
        Line ids(p.size());
        for(int j=0;j<int(p.size());j++){
            ids[j]=prev.find(p[j]);
            assert(ids[j]==next.find(q[j]));
        }
        auto rows=later(a);
        for(int u=0;u+K<=int(a.size());u++){
            counts.total+=eyes.size();
            int left=ids[u],right=ids[u+K-A];
            if(left>=0) for(int h:members[left][0]) test(eyes[h],&rows[u],&b[u],counts);
            if(right>=0) for(int h:members[right][1]) if(eyes[h].first!=left)
                test(eyes[h],&rows[u],&b[u],counts);
        }
    }
};

int main(){
    ios_base::sync_with_stdio(false);
    int trials=get();
    while(trials--){
        Index instance;
        instance.add(read_line());
        Line s=read_line();
        Counts c;
        instance.scan(s,s,c);
        assert(get()==c.one && get()==c.two);
    }
    Index idx;
    for(int i=0;i<9;i++) idx.add(read_line());
    vector<Line> poems(50);
    for(auto &s:poems) s=read_line();
    for(int key=0;key<24;key++){
        int maps[10][N],sw[10][N],adds[10];
        for(auto &row:maps) for(int &v:row) v=get();
        int drift=get(),cumulative=get();
        for(int &v:adds) v=get();
        for(auto &row:sw) for(int &v:row) v=get();
        Counts counts;
        for(int phase=0;phase<10;phase++) for(auto &p:poems){
            int n=p.size();
            Line a(n),b(n);
            int total=0,constant=cumulative && phase?maps[phase-1][0]:0;
            for(int i=0;i<n;i++){
                int j=(phase+i)%10;
                a[i]=(maps[j][p[i]]+drift*((phase+i)/10))%N;
                total=adds[j]+(cumulative?total:0);
                b[i]=(sw[j][p[i]]+total)%N;
                assert(a[i]==(b[i]+constant)%N);
            }
            idx.scan(a,b,counts);
        }
        cout<<counts.total<<" "<<counts.candidates<<" "<<counts.one<<" "<<counts.two<<endl;
        cerr<<"completed declaration "<<key+1<<endl;
    }
}
