// Anonymous two-copy constructions. No negative on the full-size packets.
#include <iostream>
#include <algorithm>
#include <array>
#include <vector>
#include <ctime>
#include <cmath>
#include <cassert>
using namespace std;
using Wide=__uint128_t;
using Domains=array<Wide,8>;
Wide bit(int i){return Wide(1)<<i;}
int pop(Wide q){return __builtin_popcountll(q)+__builtin_popcountll(q>>64);}
int first(Wide q){return uint64_t(q)?__builtin_ctzll(q):64+__builtin_ctzll(q>>64);}
double cpu(){return double(clock())/CLOCKS_PER_SEC;}
struct Group{
    int b,c;
    Wide sites;
    Domains digits;
    double score;
};
struct Search{
    vector<Group> v;
    int n,l,lo[8][82],hi[8][82],chosen[41];
    long long trials=0;
    Domains answer;
    bool cap=false;
    double deadline;
    void read(int nv){
        assert(n<=82 && l<=8);
        for(int r=0;r<l;r++)for(int j=0;j<n;j++){
            lo[r][j]=1;hi[r][j]=n-1;
        }
        for(int i=0;i<nv;i++){
            int x,y,s;cin>>x>>y>>s;
            int r=x%l,b=(x+y)%n;
            if(2LL*s>2147483647)hi[r][b]=min(hi[r][b],y);
            else lo[r][b]=max(lo[r][b],y+1);
        }
        for(int b=0;b<n;b++)for(int c=b+1;c<n;c++){
            Group g={b,c,bit(b)|bit(c),{},0};
            int d=c-b;
            bool ok=true;
            for(int r=0;r<l;r++){
                for(int w=0;w<(r?n:1);w++){
                    int i=b-w;if(i<0)i+=n;
                    int j=c-w;if(j<0)j+=n;
                    if(lo[r][i]<=n-d && n-d<=hi[r][i] && lo[r][j]<=d && d<=hi[r][j])
                        g.digits[r]|=bit(w);
                }
                if(!g.digits[r]){ok=false;break;}
                g.score+=log(pop(g.digits[r]));
            }
            if(ok)v.push_back(g);
        }
        stable_sort(v.begin(),v.end(),[](auto &a,auto &b){return a.score>b.score;});
    }
    bool search(int depth,int need,int start,Wide used,const Domains &dom){
        if(!need){answer=dom;return true;}
        for(int i=start;i<=int(v.size())-need && !cap;i++){
            if(((++trials)&8191)==0 && cpu()>=deadline){cap=true;return false;}
            auto &g=v[i];
            if(used&g.sites)continue;
            Domains now={};
            bool ok=true;
            for(int r=0;r<l;r++)if(!(now[r]=dom[r]&g.digits[r])){ok=false;break;}
            if(!ok)continue;
            chosen[depth]=i;
            if(search(depth+1,need-1,i+1,used|g.sites,now))return true;
        }
        return false;
    }
};
int main(){
    ios_base::sync_with_stdio(false);cin.tie(nullptr);cout.precision(12);
    while(true){
        Search a;
        int nv,top,bottom;
        double budget;
        if(!(cin>>a.n>>a.l>>nv>>top>>bottom>>budget))break;
        double start=cpu();
        a.read(nv);
        Domains dom;dom.fill(bit(a.n)-1);dom[0]=1;
        int best=0,caps=0;
        for(int k=top;k>=bottom;k--){
            a.deadline=start+budget*(k==bottom?1:(k==top?.68:k==top-1?.89:.96));
            a.cap=false;
            if(a.search(0,k,0,0,dom)){best=k;break;}
            if(a.cap)caps++;
        }
        cout<<best<<" "<<caps<<" "<<a.trials<<" "<<cpu()-start;
        if(best){
            for(int i=0;i<a.l;i++)cout<<" "<<first(a.answer[i]);
            for(int j=0;j<best;j++){
                auto &g=a.v[a.chosen[j]];cout<<" "<<g.b<<" "<<g.c;
            }
        }
        cout<<endl;
    }
}
