// Second lower-bound proof. Enumerate masks *before* looking for any
// embedding, extend a partial rank tuple only if greedy reading succeeds.
// Independent of the slack domains in robust.cpp.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using V=vector<int>;
using TT=vector<array<int,83>>;
TT nextpos(const V& y){
    TT t(y.size()+1);
    t.back().fill(int(y.size()+1));
    for(int i=int(y.size())-1;i>=0;i--){
        t[i]=t[i+1];
        t[i][y[i]]=i+1;
    }
    return t;
}
struct Track {
    string src;
    int start;
    TT table;
    Track(string s,int offset,const V& y):src(s),start(offset),table(nextpos(y)){}
    bool accepts(long long mask,const int* values) const{
        int pos=0,n=int(table.size())-1;
        for(int i=0;i<int(src.size());i++){
            int v=values[src[i]-'A'];
            if(v<0 || (mask&(1LL<<(i+start))))pos++;
            else pos=table[pos][v];
            if(pos>n)return false;
        }
        return true;
    }
};
struct Verify {
    Track x,y;
    string s;
    V pos[26],types,erasable;
    V viable[26][128];
    int ranks[26],subset[26],order[26],count=0;
    bool used[83]{};
    long long leaves=0,calls=0;
    Verify(string a,string b,const V& u,const V& v,bool protect):
        x(a,0,u),y(b,int(a.size()),v),s(a+b){
        fill_n(ranks,26,-1);
        for(int i=0;i<int(s.size());i++){
            int c=s[i]-'A';
            if(pos[c].empty())types.push_back(c);
            pos[c].push_back(i);
            if(!protect || !(i==2 || (i>=14 && i<28) || i>=int(s.size())-7))erasable.push_back(i);
        }
        // A bit in a per-letter subset means that use is omitted.
        for(int c:types){
            int k=int(pos[c].size());assert(k<=7);
            for(int z=0;z<(1<<k)-1;z++){
                long long m=0;
                for(int j=0;j<k;j++)if(z&(1<<j))m|=1LL<<pos[c][j];
                for(int r=0;r<83;r++){
                    ranks[c]=r;
                    if(x.accepts(m,ranks) && y.accepts(m,ranks))viable[c][z].push_back(r);
                }
                ranks[c]=-1;
            }
        }
    }
    bool extend(long long mask,int depth){
        calls++;
        if(depth==count)return true;
        int c=order[depth];
        for(int r:viable[c][subset[c]])if(!used[r]){
            ranks[c]=r;
            if(x.accepts(mask,ranks) && y.accepts(mask,ranks)){
                used[r]=true;
                if(extend(mask,depth+1))return true;
                used[r]=false;
            }
            ranks[c]=-1;
        }
        return false;
    }
    bool any(int i,int k,long long mask){
        if(k>0){
            for(int j=i;j<=int(erasable.size())-k;j++)
                if(any(j+1,k-1,mask|(1LL<<erasable[j])))return true;
            return false;
        }
        leaves++;
        count=0;
        for(int c:types){
            int z=0,j=0;
            for(int l:pos[c])z|=((mask>>l)&1)<<j++;
            if(z==(1<<j)-1)continue;
            if(viable[c][z].empty())return false;
            subset[c]=z;
            order[count++]=c;
        }
        sort(order,order+count,[&](int a,int b){
            return viable[a][subset[a]].size()<viable[b][subset[b]].size();
        });
        return extend(mask,0);
    }
};
int main(){
    auto start=chrono::steady_clock::now();
    vector<V> x(9);
    for(auto& row:x){int n,v;cin>>n>>v;row.resize(n-1);for(int& c:row)cin>>c;}
    string key,a,b;int h;
    while(cin>>key>>a>>b>>h){
        if(key!="split" && key!="fused")continue;
        if(h){a+=b.substr(h);b.clear();}
        for(int protect=0;protect<=(h?0:1);protect++){
            long long masks=0,nodes=0;
            int k=h?5:4+protect;
            for(int p=0;p<9;p++)for(int q=0;q<9;q++)if((p==q)==bool(h)){
                Verify check(a,b,x[p],h?V{}:x[q],protect);
                if(check.any(0,k,0)){
                    cout<<"unexpected witness "<<key<<" "<<protect<<" "<<p<<" "<<q<<"\n";
                    return 1;
                }
                masks+=check.leaves;
                nodes+=check.calls;
            }
            cout<<key<<" protected="<<protect<<" masks="<<k<<" impossible "<<masks<<" "<<nodes<<" "
                <<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n"<<flush;
        }
    }
}
