// Cover translates by a common small alphabet. Failure certificates are replayed
// as intersections of absent ranks on independently calculated centered data.
#include <iostream>
#include <map>
#include <vector>
#include <array>
#include <algorithm>
#include <bitset>
#include <cassert>
#include <chrono>
#include <string>
using namespace std;
using B=unsigned __int128;
using F=bitset<83>;
using Rows=vector<vector<int>>;
using Clock=chrono::steady_clock;
int wt(B v){return __builtin_popcountll(v)+__builtin_popcountll(v>>64);}
int mod(int v){return (v%83+83)%83;}
struct Node {
    pair<int,char> tag;
    B present=0;
    F missing;
    int origin=-1;
    array<B,83> u;
    array<F,83> h;
    Node(){missing.set();}
    void prepare(){
        for(int i=0;i<83;i++){
            u[i]=((present<<i)&((B(1)<<83)-1))|(present>>(83-i));
            h[i]=(missing>>i)|(missing<<(83-i));
        }
        assert(wt(present)+missing.count()==83);
    }
};
struct Solver{
    vector<Node> a;
    int k;
    long long visits=0;
    Clock::time_point deadline;
    void prepare(){
        for(auto &x:a)x.prepare();
        sort(a.begin(),a.end(),[](auto const& x,auto const& y){
            return wt(x.present)==wt(y.present)?x.tag<y.tag:wt(x.present)>wt(y.present);});
    }
    bool capped(){
        return ++visits>20000000 || (visits%16384==0 && Clock::now()>deadline);
    }
    int cover(size_t i,B mask){
        if(i==a.size())return 1;
        if(capped())return -1;
        for(B x:a[i].u){
            B v=mask|x;
            if(wt(v)<=k){
                int ans=cover(i+1,v);
                if(ans)return ans;
            }
        }
        return 0;
    }
    int holes(size_t i,F mask){
        if(i==a.size())return 1;
        if(capped())return -1;
        for(F x:a[i].h){
            F v=mask&x;
            if(int(v.count())>=83-k){
                int ans=holes(i+1,v);
                if(ans)return ans;
            }
        }
        return 0;
    }
    int check(int cap,long long &work){
        k=cap;
        visits=0;
        int d=wt(a[0].present)>k?0:cover(1,a[0].present);
        work+=visits;
        if(d<0)return d;
        visits=0;
        int e=int(a[0].missing.count())<83-k?0:holes(1,a[0].missing);
        work+=visits;
        if(e<0)return e;
        assert(e==d);
        return d;
    }
};
Solver make(const Rows& rows,string key,int r,int b,Clock::time_point end,bool plant=false){
    int m=key.size();
    map<pair<int,char>,Node> groups;
    B known=0;
    for(const auto& c:rows){
        vector<int> p;
        for(int t=0;t<int(c.size());t++){
            p.push_back(t<m?c[t]:mod(c[t]-b*c[t-1]+r*p[t-m]));
            if(t<3*m)continue;
            auto tag=make_pair(t/m,key[t%m]);
            Node &g=groups[tag];
            g.tag=tag;
            g.present|=B(1)<<p[t];
            int x=0,coef=1;
            for(int j=t;j>=0;j-=m){
                x=mod(x+coef*c[j]);
                if(j>=m) x=mod(x-coef*b*c[j-1]);
                coef=mod(coef*r);
            }
            assert(x==p[t]);
            if(g.origin<0)g.origin=x;
            g.missing.reset(mod(x-g.origin));
            if(plant){
                int delta=key[t%m]-65;
                for(int j=0;j<t/m;j++)delta=mod(r*delta+31);
                known|=B(1)<<mod(x+delta);
            }
        }
    }
    if(plant)assert(wt(known)<=30);
    Solver s;
    s.deadline=end;
    for(auto &g:groups)s.a.push_back(g.second);
    s.prepare();
    return s;
}
void finite(){
    long long work=0;
    for(int q=1;q<=24;q++){
        Solver s;
        s.deadline=Clock::now()+chrono::seconds(5);
        for(int j=0;j<3;j++){
            Node n;
            n.tag={j,'x'};
            for(int z=0;z<q+4;z++){
                int x=mod(z*z+q*z*(j+1)+j);
                n.present|=B(1)<<x;
                n.missing.reset(x);
            }
            s.a.push_back(n);
        }
        s.prepare();
        int low=83;
        for(B v:s.a[1].u)for(B w:s.a[2].u)low=min(low,wt(v|w|s.a[0].present));
        assert(s.check(low,work)==1 && s.check(low-1,work)==0);
    }
}
int main(int argc,char**argv){
    finite();
    int stage=stoi(argv[1]);
    int n;
    cin>>n;
    Rows rows(n);
    for(auto &c:rows){
        int l;
        cin>>l;
        c.resize(l);
        for(auto &x:c)cin>>x;
    }
    auto end=Clock::now()+chrono::seconds(600);
    for(string k:{"SANGUINARIUM","SANGUISEXSANGUIS"}){
        for(int lang=0;lang<2;lang++){
            string book; cin>>book;
            for(int r=0;r<83;r++){
                Rows enc;
                int i=0,m=k.size();
                for(auto& row:rows){
                    vector<int> c,p;
                    for(int t=0;t<int(row.size());t++){
                        int x=book.at(i++)-'A';
                        p.push_back(x);
                        c.push_back(mod(t<m?x-(k[t]-65):x+c.back()-r*p[t-m]-31));
                    }
                    enc.push_back(c);
                }
                make(enc,k,r,1,end,true);
            }
        }
    }
    for(int b=stage;b<=(stage==2?82:stage);b++)
        for(string k:{"SANGUINARIUM","SANGUISEXSANGUIS"}){
            long long work=0;
            int counts[2][3]={};
            for(int r=0;r<83;r++){
                if(Clock::now()>end){counts[0][0]++;counts[1][0]++;continue;}
                Solver s=make(rows,k,r,b,end);
                int i=0;
                for(int cap:{30,45}){
                    int result=s.check(cap,work);
                    counts[i++][result+1]++;
                }
            }
            cout<<b<<" "<<k.size()<<" "<<work;
            for(auto& row:counts)for(int x:row)cout<<" "<<x;
            cout<<endl;
        }
}
