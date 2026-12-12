// Anonymous necessary inventory bounds, without choosing a sign chart.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Mask=unsigned __int128;
using Set=vector<uint64_t>;
constexpr int L=16;
using Holds=array<Mask,L>;
struct Window {
    Holds ranks{};
    Mask all=0;
    int panel,start,space;
    bool clean=true;
    vector<int> plain,cipher;
};
vector<Window> win[4];
vector<Set> edge[4][4];
int order_[4],choice[4];
bool two,reverse_;
long long groups[16][18][2];
uint64_t digest[16][18][2];
int bits(Mask x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
bool compatible(const Window &a,const Window &b){
    if(a.panel==b.panel)return false;
    if(two) {
        for(int i=0;i<L;i++) if(bits(a.ranks[i]|b.ranks[i])>2)return false;
    } else {
        for(int i=0;i<L;i++) if(a.ranks[i]&(b.all^b.ranks[i]))return false;
    }
    return true;
}
bool replay(const Window &a,const Window &b){
    if(a.panel==b.panel)return false;
    if(!two){
        for(int j=0;j<(int)a.cipher.size();j++)
            if((b.all&((Mask)1<<a.cipher[j])) && !(b.ranks[a.plain[j]]&((Mask)1<<a.cipher[j])))return false;
    } else {
        for(int j=0;j<(int)a.cipher.size();j++){
            int t=a.plain[j];
            Mask u=a.ranks[t]|b.ranks[t];
            if(u)u&=u-1;
            if(u && (u&(u-1)))return false;
        }
    }
    return true;
}
void record(int subset,const Holds &x){
    int c=0,spaces=0,common=1,d=-1;
    uint64_t id=0;
    if(reverse_){
        bool seen[L][83]={};
        int count[L]={};
        for(int i=0;i<4;i++)if((subset>>i)&1){
            auto &a=win[i][choice[i]];
            for(int j=0;j<(int)a.plain.size();j++){
                int t=a.plain[j],r=a.cipher[j];
                if(!seen[t][r]){seen[t][r]=true;c=max(c,++count[t]);}
            }
        }
        if(two && c>2)return;
    } else for(auto r:x)c=max(c,bits(r));
    for(int i=0;i<4;i++)if((subset>>i)&1){
        auto &a=win[i][choice[i]];
        spaces|=a.space<<i;
        if(a.start>24 || (d>=0 && a.start!=d))common=0;
        d=a.start;
        id=(id<<12)|(choice[i]+1);
    }
    if(spaces && spaces!=subset)common=0;
    assert(c<18);
    // Deterministic tuple fingerprint, accumulated modulo 2^64.
    id=(id^(id>>30))*0xbf58476d1ce4e5b9ULL;
    id=(id^(id>>27))*0x94d049bb133111ebULL;
    id^=id>>31;
    groups[spaces][c][common]++;
    digest[spaces][c][common]+=id;
}
void search(int depth,int size,int subset,const array<Set,4>&possible,const Holds &used){
    if(depth==size){record(subset,used);return;}
    int i=order_[depth];
    for(int k=0;k<(int)possible[i].size();k++){
        uint64_t word=possible[i][k];
        while(word){
            int a=64*k+__builtin_ctzll(word);
            word&=word-1;
            choice[i]=a;
            Holds next=used;
            bool ok=true;
            if(!reverse_)for(int t=0;t<L;t++){
                next[t]|=win[i][a].ranks[t];
                if(two && bits(next[t])>2){ok=false;break;}
            }
            if(!ok)continue;
            array<Set,4> follow;
            for(int h=depth+1;h<size;h++){
                int j=order_[h];
                const Set &u=possible[j],&v=edge[i][j][a];
                follow[j].resize(u.size());
                uint64_t any=0;
                for(size_t t=0;t<u.size();t++)any|=(follow[j][t]=u[t]&v[t]);
                if(!any){ok=false;break;}
            }
            if(ok)search(depth+1,size,subset,follow,next);
        }
    }
}
int main(){
    for(int i=0;i<4;i++){
        int n;cin>>n;
        win[i].resize(n);
        for(auto &a:win[i]){
            cin>>a.panel>>a.start>>a.space;
            for(auto *v:{&a.plain,&a.cipher}){
                v->resize(16+a.space);for(int &x:*v)cin>>x;
            }
            for(size_t j=0;j<a.plain.size();j++){
                int c=a.plain[j],x=a.cipher[j];
                assert(c>=0 && c<L && x>=0 && x<83);
                Mask m=(Mask)1<<x;
                if((a.all&m) && !(a.ranks[c]&m))a.clean=false;
                a.ranks[c]|=m;a.all|=m;
            }
        }
    }
    for(bool mode:{true,false})for(bool flip:{false,true}){
        two=mode;reverse_=flip;
        array<Set,4> initial;
        for(int i=0;i<4;i++){
            initial[i].resize((win[i].size()+63)/64);
            for(size_t k=0;k<win[i].size();k++){
                auto &a=win[i][k];
                bool pass=two||a.clean;
                if(two)for(auto x:a.ranks)if(bits(x)>2)pass=false;
                if(pass)initial[i][k/64]|=1ULL<<(k%64);
            }
        }
        for(int i=0;i<4;i++)for(int j=0;j<4;j++)if((i<j && !flip)||(i>j && flip)){
            edge[i][j].assign(win[i].size(),Set(initial[j].size()));
            for(size_t k=0;k<win[i].size();k++)if((initial[i][k/64]>>(k%64))&1){
                auto &r=edge[i][j][k];
                for(size_t z=0;z<win[j].size();z++)if((initial[j][z/64]>>(z%64))&1){
                    bool ok=flip?replay(win[i][k],win[j][z]):compatible(win[i][k],win[j][z]);
                    if(ok)r[z/64]|=1ULL<<(z%64);
                }
            }
        }
        for(int subset=1;subset<=15;subset++){
            if(!two && subset!=15)continue;
            int n=0;
            for(int i=0;i<4;i++)if((subset>>i)&1)order_[n++]=i;
            if(flip)reverse(order_,order_+n);
            search(0,n,subset,initial,Holds{});
            for(int i=0;i<16;i++)for(int c=1;c<18;c++)for(int d=0;d<2;d++){
                if(groups[i][c][d])cout<<mode<<" "<<flip<<" "<<subset<<" "<<i<<" "<<c<<" "<<d<<" "<<groups[i][c][d]<<" "<<digest[i][c][d]<<"\n";
                groups[i][c][d]=digest[i][c][d]=0;
            }
        }
    }
}
