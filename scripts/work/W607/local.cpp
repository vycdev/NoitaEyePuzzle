#include <algorithm>
#include <array>
#include <iostream>
#include <numeric>
#include <cassert>
#include <vector>
using namespace std;
using Mask=unsigned __int128;
using Row=array<int,83>;
using Rows=vector<vector<int>>;
Mask bit(int i){return Mask(1)<<i;}
int low(Mask m){return (unsigned long long)m?__builtin_ctzll(m):64+__builtin_ctzll(m>>64);}
int pop(Mask m){return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
Mask full=bit(83)-1;
using G=array<Mask,83>;
int X(const vector<int>& y,Mask ban){
    Row succ,rep; succ.fill(-1);iota(rep.begin(),rep.end(),0);
    int prev=-1;
    auto find=[&](int i){while(i!=rep[i])i=rep[i];return i;};
    for(int r:y)if(!(bit(r)&ban)){
        if(prev>=0){
            int &v=succ[prev];
            if(v<0)v=r;
            else rep[find(v)]=find(r);
        }
        prev=r;
    }
    Row size{};
    for(int i=0;i<83;i++)if(++size[find(i)]>20)return 0;
    int count[83*83]={};
    for(int i=0;i<83;i++)if(succ[i]>=0){
        int k=find(i)*83+find(succ[i]);
        if(++count[k]>5)return 1;
    }
    return 2;
}
int other(const vector<int>& y,Mask ban){
    G back{},out{};
    int s=-1;
    for(auto i=y.rbegin();i!=y.rend();i++)if(!(ban&bit(*i))){
        if(s>=0){
            back[s]|=bit(*i);
            out[*i]|=bit(s);
        }
        s=*i;
    }
    Mask free=full^ban,left=free;
    vector<pair<Mask,Mask>> comps;
    while(free){
        Mask c=0,par=0,q=bit(low(free));
        while(q){
            c|=q;free^=q;
            Mask p=0;
            for(;q;q&=q-1)p|=back[low(q)];
            p&=left;left^=p;par|=p;
            for(;p;p&=p-1)q|=out[low(p)];
            q&=free;
        }
        if(pop(c)>20)return 0;
        comps.push_back({c,par});
    }
    for(auto &a:comps)if(pop(a.first)>5)for(auto &b:comps)
        if(pop(a.first&b.second)>5)return 1;
    return 2;
}
G leaders(const Rows& Y,Mask ban){
    G g;g.fill(full^ban);
    for(auto &y:Y){
        Mask seen=0;
        for(int r:y){
            if(ban&bit(r)){seen=0;continue;}
            if(!(seen&bit(r)))g[r]&=seen;
            seen|=bit(r);
        }
    }
    // Reverse each block, so the positions still to visit are earlier.
    G h;h.fill(full^ban);
    for(auto &y:Y){
        int i=0;
        while(i<int(y.size())){
            int j=i;Mask block=0;
            while(j<int(y.size())&&!(ban&bit(y[j])))block|=bit(y[j++]);
            Row first;
            for(int k=j-1;k>=i;k--)first[y[k]]=k;
            for(int k=j-1;k>=i;k--)if(first[y[k]]==k){
                block^=bit(y[k]);
                h[y[k]]&=block;
            }
            i=j+1;
        }
    }
    assert(g==h);
    return g;
}
int forced(const Rows& Y,Mask ban){
    auto g=leaders(Y,ban);
    return count(g.begin(),g.end(),Mask(0));
}
int main(){
    int mode;
    while(cin>>mode){
        Rows Y(9);
        for(auto &y:Y){int n;cin>>n;y.resize(n);for(int &r:y)cin>>r;}
        if(mode>=0){
            int a,b,c;cin>>a>>b>>c;
            Mask s=0;
            if(mode>=1)s|=bit(a);
            if(mode>=2)s|=bit(b);
            if(mode>=3)s|=bit(c);
            if(mode==4){
                for(auto &y:Y)assert(X(y,s)==2&&other(y,s)==2);
            }else assert(forced(Y,s)<=23-mode);
            cout<<"ok\n";continue;
        }
        for(auto &y:Y){
            int m[3]={};
            for(int a=0;a<81;a++)for(int b=a+1;b<82;b++)for(int c=b+1;c<83;c++){
                Mask ban=bit(a)|bit(b)|bit(c);
                int k=X(y,ban);
                assert(k==other(y,ban));
                m[k]++;
            }
            cout<<m[0]<<" "<<m[1]<<" "<<m[2]<<" "<<X(y,bit(80)|bit(81)|bit(82))<<endl;
        }
        for(int k=0;k<=3;k++){
            Row hist{};int all=0;
            auto visit=[&](auto &&self,int j,int n,Mask ban)->void{
                if(!n){int t=forced(Y,ban);if(t==83)all++;else hist[t]++;return;}
                for(int r=j;r<=83-n;r++)self(self,r+1,n-1,ban|bit(r));
            };
            visit(visit,0,k,0);
            for(int t:hist)cout<<t<<" ";
            cout<<all<<endl;
        }
    }
}
