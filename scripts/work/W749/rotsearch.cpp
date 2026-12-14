#include "audit.hpp"
#include <fstream>
using Word = array<unsigned char,33>;
using Bits = __uint128_t;
inline Bits unit(int pos){return Bits(1)<<pos;}
inline int lowest(Bits v){return U(v)?__builtin_ctzll(U(v)):64+__builtin_ctzll(U(v>>64));}
struct Trial{
    Packet &r;
    int order[9]={4,5,0,1,2,3,6,7,8};
    U reached[9]={},digest[9]={},opened=0;
    int initial[2][33];
    int must[2];
    explicit Trial(Packet& data):r(data){
        if(r.n!=9)for(int i=0;i<r.n;i++)order[i]=i;
    }
    void count(int t,U id){reached[t]++;digest[t]+=mix(id+1);}
    // First check: condition the first panel on the first occurrence of each possible space.
    void visit(const Word& key,int sp,int start,U id){
        for(int p=0;p<r.n;p++,start=0){
            auto& panel=r.p[order[p]];
            for(int t=start;t<panel.n;){
                int j=0;
                for(;t+j<panel.n;j++){
                    int a=panel.table[t][j];
                    int diff=(a<0?~a:a)-key[j];
                    if(diff<0)diff+=r.m;
                    if(diff==sp){if(!j)return;break;}
                    if(j==r.w||a<0)return;
                }
                t+=j+1;
            }
            count(p,id);
        }
    }
    void forward(const Word& key,U idx){
        auto &p=r.p[order[0]];
        Bits pending=unit(r.m)-1;
        for(int j=0;j<p.n;j++){
            int a=p.table[0][j];
            int x=(a<0?~a:a)-key[j];
            if(x<0)x+=r.m;
            if(pending&unit(x)){
                pending^=unit(x);
                if(j){opened++;visit(key,x,j+1,idx*r.m+x);}
            }
            if(j==r.w||a<0)return;
        }
        for(;pending;pending&=pending-1){
            int x=lowest(pending);
            opened++;visit(key,x,p.n,idx*r.m+x);
        }
    }
    // Independent check: each long head needs a legal separator in its own first window.
    // Intersect these necessary sets. Replay W3, then E3, then the remaining panels.
    int next(int s)const{
        int u=(s%127773)*16807-2836*(s/127773);
        return u<0?u+P:u;
    }
    int advance(int u,int z)const{return (r.mul?U(u)*z:U(u)+z)%P;}
    int shift(int u)const{return (U(2*(r.m-1))*u+P)/(2ULL*P);}
    void heads(){
        swap(order[0],order[1]);
        for(int p=0;p<2;p++){
            auto& panel=r.p[order[p]];
            int s=r.stop;
            must[p]=-1;
            for(int j=0;j<panel.n;j++){
                int u=next(s);
                initial[p][j]=(panel.y[j]+r.m-shift(u))%r.m;
                s=advance(u,panel.z[j]);
                if(!s||j==r.w){must[p]=j;break;}
            }
        }
    }
    void direct(const Word& key,int sp,U id){
        for(int p=0;p<r.n;p++){
            auto& panel=r.p[order[p]];
            int s=r.stop, j=0;
            for(int t=0;t<panel.n;t++){
                int u=next(s);
                int x=panel.y[t]-shift(u)-key[j];
                if(x<0)x+=r.m;
                if(x<0)x+=r.m;
                if(x==sp){
                    if(!j)return;
                    s=r.stop;j=0;
                }else{
                    if(++j>r.w)return;
                    s=advance(u,panel.z[t]);
                    if(!s)return;
                }
            }
            if(p)count(p,id);
        }
    }
    void pair_screen(const Word& key,U idx){
        Bits both=unit(r.m)-1;
        for(int p=0;p<2;p++){
            auto possible=[&](int j){
                int x=initial[p][j]-key[j];
                return unit(x<0?x+r.m:x);
            };
            Bits mask=must[p]<0?both:0;
            for(int j=1;j<=must[p];j++)mask|=possible(j);
            both&=mask&~possible(0);
        }
        for(;both;both&=both-1){
            opened++;
            int position=lowest(both);
            direct(key,position,idx*r.m+position);
        }
    }
    void run(int i,const vector<Word>&keys,bool replay){
        if(replay)heads();
        for(size_t j=0;j<keys.size();j++){
            if(!(j&8191))budget();
            if(replay)pair_screen(keys[j],j);
            else forward(keys[j],j);
        }
        cout<<"["<<i<<","<<keys.size()*r.m<<","<<opened;
        for(int j=0;j<r.n;j++)cout<<",["<<reached[j]<<","<<digest[j]<<"]";
        cout<<","<<elapsed()<<"]"<<endl;
    }
};
int main(int argc,char**argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc==3);
    bool replay=string(argv[1])=="replay";
    int n;cin>>n;
    Packet t;
    vector<Word> keys;
    if(string(argv[2])=="check"){
        for(int i=0;i<n;i++){
            t.read();
            int nk;cin>>nk;keys.resize(nk);
            for(auto& k:keys)for(int j=0;j<=t.w;j++){int v;cin>>v;k[j]=v;}
            Trial(t).run(i,keys,replay);
        }
    }else{
        int nw;cin>>nw;
        for(int i=0;i<nw;i++){
            int len,v;cin>>len;while(len--)cin>>v;
        }
        ifstream f(argv[2],ios::binary|ios::ate);
        auto size=f.tellg();assert(size>0 && size%33==0);
        keys.resize(size/33);
        f.seekg(0);f.read(reinterpret_cast<char*>(keys.data()),size);
        assert(f);
        for(int i=0;i<n;i++){t.read();Trial(t).run(i,keys,replay);}
    }
    assert(cin);
}
