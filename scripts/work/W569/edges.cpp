// Independent minimum cost under per-panel disjoint homophones.
// Splits the source at the last consumed cell of each physical panel.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using U=uint64_t;
const int INF=10000;
long long visits=0;
struct Opt{
    int loss=INF;
    U ties=0, mask=0;
    int offset=0;
    void put(int c,U ways,U example,int l){
        if(c<loss){loss=c;ties=0;mask=example;offset=l;}
        if(c==loss)ties+=ways;
    }
};
struct Scores{
    int cnt[83][26]={}, peak[83]={};
    int push(int x,int c){
        if(++cnt[x][c]<=peak[x])return 1;
        ++peak[x];
        return 0;
    }
    void pop(int x,int c,int old){
        --cnt[x][c];
        peak[x]=old;
    }
};
struct Segment{
    // Forward: suffix on right panel, or complete quote on one panel.
    // Backward: reversed prefix on left panel.
    // Middle: fill panel exactly, append best right-panel continuation.
    const string s;
    const vector<int> v;
    const vector<U> bit;
    const int m,n;
    const vector<Opt>* endings;
    vector<vector<int>> lb;
    Scores active;
    Opt best;
    int begin;
    Segment(string text,vector<int> wire, vector<U> pos,const vector<Opt>* tail=nullptr):
      s(text),v(wire),bit(pos),m(s.size()),n(v.size()),endings(tail),lb(m+1,vector<int>(n+1,-1)){}
    int terminal(int i,int p){
        if(endings) return p==n && i<m ? (*endings)[i].loss : INF;
        return i==m?0:INF;
    }
    // A lower bound: allow a new alphabet every eight optional spaces.
    int lower(int i,int p){
        int &val=lb[i][p];
        if(val==-1){
            Scores block;
            val=bound(i,p,block,8);
        }
        return val;
    }
    int bound(int i,int p,Scores &block,int k){
        if(i==m || p==n)return terminal(i,p);
        if(k==0)return lower(i,p);
        if(s[i]=='_'){
            int a=bound(i+1,p,block,k-1);
            return a?min(a,bound(i+1,p+1,block,k-1)):0;
        }
        int x=v[p],c=s[i]-'A',old=block.peak[x];
        int delta=block.push(x,c);
        int val=delta+bound(i+1,p+1,block,k);
        block.pop(x,c,old);
        return val;
    }
    void walk(int i,int p,int cost,U mask){
        ++visits;
        if(cost>best.loss)return;
        if(i==m || p==n){
            if(terminal(i,p)<INF){
                if(endings){
                    auto &e=(*endings)[i];
                    best.put(cost+e.loss,e.ties,mask|e.mask,begin);
                }else best.put(cost,1,mask,begin);
            }
            return;
        }
        if(s[i]=='_'){
            int a=lower(i+1,p),b=lower(i+1,p+1);
            for(int t=0;t<2;++t){
                bool keep=t^(b<a);
                if(cost+(keep?b:a)<=best.loss)
                    walk(i+1,p+keep,cost,mask|(keep?bit[i]:0));
            }
        }else{
            int x=v[p],c=s[i]-'A',old=active.peak[x];
            int delta=active.push(x,c);
            walk(i+1,p+1,cost+delta,mask);
            active.pop(x,c,old);
        }
    }
    Opt solve(int i,int p,int cap,bool backwards=false){
        best=Opt{};
        best.loss=cap;
        begin=p;
        U mask=0;
        if(backwards && s[i]=='_'){mask=bit[i];++i;++p;}
        if(lower(i,p)<=cap)walk(i,p,0,mask);
        if(!best.ties)return Opt{};
        if(backwards){
            begin=m-i+int(mask!=0);
            for(int k=i;k<m;k++)if(bit[k] && !(bit[k]&best.mask))--begin;
            best.offset=n-begin;
        }
        return best;
    }
};
int main(){
    int cap,k;
    string s;
    while(cin>>cap>>s>>k){
        visits=0;
        int m=s.size(),count=0,letters=0;
        vector<U> bits;
        for(char c:s){
            if(c=='_')bits.push_back(U(1)<<count++);
            else{bits.push_back(0);letters++;}
        }
        vector<vector<int>> d(k);
        vector<int> base(k+1);
        for(int p=0;p<k;p++){
            int n;cin>>n;
            base[p+1]=base[p]+n;
            d[p].resize(n);
            for(int &x:d[p])cin>>x;
        }
        for(int p=1;p+2<k;p++)assert(m<base[p+2]-base[p]+2);
        Opt ans;
        vector<vector<Opt>> left(k,vector<Opt>(m)),right=left;
        auto update=[&](int p,Opt a,Opt b){
            if(a.ties && b.ties && a.loss+b.loss<=cap){
                ans.put(a.loss+b.loss,a.ties*b.ties,a.mask|b.mask,base[p]+a.offset);
                cap=ans.loss;
            }
        };
        for(int p=0;p<k;p++){
            Segment f(s,d[p],bits);
            int n=d[p].size();
            for(int j=0;j+letters<=n;j++)
                update(p,f.solve(0,j,cap),Opt{0,1,0,0});
            if(!p)continue;
            Segment r(string(s.rbegin(),s.rend()),vector<int>(d[p-1].rbegin(),d[p-1].rend()),
                      vector<U>(bits.rbegin(),bits.rend()));
            for(int j=0;j<m-1;++j){
                int i=m/2+(j%2?(j+1)/2:-j/2);
                left[p-1][i]=r.solve(m-i,0,cap,true);
                right[p][i]=f.solve(i,0,cap);
                update(p-1,left[p-1][i],right[p][i]);
            }
        }
        for(int p=1;p+1<k;++p){
            Segment mid(s,d[p],bits,&right[p+1]);
            for(int i=1;i<m;i++)if(left[p-1][i].loss<=cap)
                update(p-1,left[p-1][i],mid.solve(i,0,cap-left[p-1][i].loss));
        }
        cout<<ans.loss<<" "<<ans.ties<<" "<<visits<<" "<<ans.offset<<" "<<ans.mask<<endl;
    }
}
