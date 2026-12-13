// Read packets from stdin. Compare explicit recursive piles to per-digit ranks.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <vector>
#include <numeric>
using namespace std;
using Order = array<int,5>;
using Rule = array<Order,4>;
using Mask = unsigned __int128;
using Stat = pair<int,int>;
constexpr Order sprite{0,3,1,4,2};
constexpr Order base{0,1,2,3,4};
using Packet = vector<vector<int>>;

void recurse(int start,int stride,int n,const Rule &o,int d,int depth,vector<int> &p){
    if(start>=n)return;
    if(d==depth){
        for(int i=start;i<n;i+=stride)p.push_back(i);
    }else{
        for(auto j:o[d])recurse(start+stride*j,5*stride,n,o,d+1,depth,p);
    }
}

int rankAt(int i,int n,const Rule &o,int depth){
    int offset=0;
    for(int k=0;k<depth;k++){
        int digit=i%5;
        for(int j:o[k]){
            if(j==digit)break;
            offset+=(n+4-j)/5;
        }
        n=(n+4-digit)/5;
        i/=5;
    }
    return offset+i;
}

Stat summarize(const int *freq){
    int peak=0,loss=0;
    for(int i=0;i<25;i++){
        peak=max(peak,freq[i]);
        loss+=max(0,freq[i]-30);
    }
    return {peak,loss};
}

Stat direct(const Packet &x,const Rule &o,int depth,bool inv){
    vector<int> p;
    bool seen[25][83]={};
    int cnt[25]={};
    for(auto &r:x){
        p.clear();
        recurse(0,1,r.size(),o,0,depth,p);
        for(int k=0;k<int(r.size());k++){
            int t=inv?p[k]:k,i=inv?k:p[k];
            int b=5*(t%5)+i%5;
            if(!seen[b][r[t]]){
                seen[b][r[t]]=true;
                cnt[b]++;
            }
        }
    }
    return summarize(cnt);
}

Stat bitcount(const Mask *bits){
    int cnt[25];
    for(int i=0;i<25;i++)
        cnt[i]=__builtin_popcountll(bits[i])+__builtin_popcountll(bits[i]>>64);
    return summarize(cnt);
}

Stat gather(const Packet &x,const Order &a){
    Mask bits[25]={};
    for(auto &r:x){
        int pos=0;
        for(int j:a){
            for(int i=j;i<int(r.size());i+=5){
                bits[5*(pos%5)+j]|=Mask(1)<<r[pos];
                pos++;
            }
        }
    }
    return bitcount(bits);
}

Packet readpacket(){
    Packet x(9);
    for(auto &r:x){
        int n; cin>>n;
        assert(cin && n>0 && n<=135);
        r.resize(n);
        for(int &v:r){cin>>v;assert(cin && v>=0 && v<83);}
    }
    return x;
}

void controls(const Packet &src){
    for(int depth=1;depth<=4;depth++)for(int inv=0;inv<2;inv++){
        Rule o{sprite,base,sprite,Order{1,0,2,3,4}};
        auto wire=src;
        for(auto &r:wire){
            auto p=r;
            for(int i=0;i<int(r.size());i++){
                int k=rankAt(i,r.size(),o,depth);
                int t=inv?i:k, j=inv?k:i, b=5*(t%5)+j%5;
                r[t]=((b+1)*p[j]+7*b)%83;
            }
        }
        assert(direct(wire,o,depth,inv).first<=29);
    }
}

int main(){
    vector<Order> orders;
    auto perm=base;
    do { orders.push_back(perm); }while(next_permutation(perm.begin(),perm.end()));
    controls(readpacket());
    controls(readpacket());
    auto x=readpacket();
    for(int depth=1;depth<=4;depth++){
        Rule o{sprite,sprite,sprite,sprite};
        for(bool inv:{false,true}){
            auto result=direct(x,o,depth,inv);
            cout<<"D "<<depth<<" "<<inv<<" "<<result.first<<" "<<result.second<<"\n";
        }
    }
    map<Stat,int> h;
    for(auto &a:orders){
        auto s=gather(x,a);
        for(int dep=1;dep<=4;dep++){
            Rule o{a,sprite,a,sprite};
            assert(s==direct(x,o,dep,false));
        }
        h[s]++;
    }
    for(auto [s,n]:h)cout<<"F 1 "<<s.first<<" "<<s.second<<" "<<n<<"\n";
    for(int depth=1;depth<=4;depth++){
        h.clear();
        for(int bi=0;bi<(depth>=2?120:1);bi++)
        for(int ci=0;ci<(depth>=3?120:1);ci++)
        for(int di=0;di<(depth>=4?2:1);di++){
            Rule o{base,orders[bi],orders[ci],di?Order{1,0,2,3,4}:base};
            Rule sub{o[1],o[2],o[3],base};
            Mask local[9][5][5]={};
            for(int m=0;m<9;m++){
                int n=x[m].size();
                for(int t=0;t<n;t++){
                    int j=t%5;
                    int u=rankAt(t/5,(n+4-j)/5,sub,depth-1);
                    local[m][j][u%5]|=Mask(1)<<x[m][t];
                }
            }
            for(auto &a:orders){
                o[0]=a;
                Mask bits[25]={};
                for(int m=0;m<9;m++){
                    int offset=0;
                    for(int j:a){
                        for(int k=0;k<5;k++)bits[5*j+(k+offset)%5]|=local[m][j][k];
                        offset+=(x[m].size()+4-j)/5;
                    }
                }
                auto s=bitcount(bits);
                assert(s==direct(x,o,depth,true));
                h[s]++;
            }
        }
        for(auto [s,n]:h)cout<<"I "<<depth<<" "<<s.first<<" "<<s.second<<" "<<n<<"\n";
    }
}
