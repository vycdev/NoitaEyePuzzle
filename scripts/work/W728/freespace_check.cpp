// Reverse traversal. Precompute possible space indicators by radix conversion.
// For the union bound use a vector of both orders and four independent traces.
#include <algorithm>
#include <cassert>
#include <ctime>
#include <iostream>
#include <vector>
#include <cstdint>
using namespace std;
using Wide=uint64_t;
using Vec=unsigned short __attribute__((vector_size(16)));
constexpr Wide P=2147483647;
struct Bits{
    bool a,b,c,d,first,second;
};
static Bits tab[2][82];
static Vec cost[82][82];
static Vec minimums{};
static int needed[8];
static vector<int> active;
static Wide out[16][5]{};
struct Relation{ int l,r; };
struct Packet{
    vector<int> rows[9];
    vector<Relation> at[82];
    int tally[3][82]{};
    void read(int t){
        int total=0;
        for(auto& row:rows) {
            int n;cin>>n;
            row.resize(n);
            total+=4*n/3;
            for(int i=0;i<n;i++){
                cin>>row[i];
                tally[i%3][row[i]]++;
            }
            for(int i=1;i<n;i+=3)at[row[i]].push_back({row[i-1],i+1<n?row[i+1]:82});
        }
        for(int side=0;side<2;side++){
            needed[2*t+side]=minimums[2*t+side]=(total+9)/10;
            for(int x=0;x<82;x++){
                auto f=tab[side][x];
                for(int s=0;s<82;s++)
                    cost[x][s][2*t+side]=tally[0][s]*f.a+tally[1][s]*(f.b||f.c)+tally[2][s]*f.d;
            }
        }
    }
    void test(int side,int room,const int* code,const int* position,Wide* counts,int threshold){
        counts[0]++;
        for(int stage=0;stage<2;stage++) {
            for(int x:active) {
                Bits f=tab[side][x];
                if((f.b&&f.c)!=stage)continue;
                for(auto [l,r]:at[position[x]]) {
                    bool ok=(f.b && tab[side][code[l]].first)
                           ||(f.c && r!=82 && tab[side][code[r]].second);
                    if(!ok && --room<0)return;
                }
            }
            counts[stage+1]++;
        }
        bool yes=false,shorter=false;
        for(int v=80;v>=0;--v){
            int occurrences=0,maximum=0;
            bool adjacent=false;
            for(auto& row:rows){
                int previous=-2,offset=0;
                for(int i=0;i<int(row.size());i+=3) {
                    int n=min(3,int(row.size())-i),number=0;
                    for(int j=0;j<3;j++){
                        int k=side?2-j:j;
                        int y=k<n?code[row[i+k]]:0;
                        number=number*81+(y==81?v:y);
                    }
                    int divisor=side?1:19683;
                    for(int j=0;j<n*4/3;j++,offset++){
                        if((number/divisor)%27==26){
                            adjacent|=previous==offset-1;
                            maximum=max(maximum,offset-(previous<0?0:previous+1));
                            previous=offset;
                            occurrences++;
                        }
                        if(side)divisor*=27;else divisor/=27;
                    }
                }
                maximum=max(maximum,offset-(previous<0?0:previous+1));
                if(adjacent)break;
            }
            if(!adjacent && occurrences>=threshold){
                yes=true;
                shorter|=maximum<=40;
            }
        }
        counts[3]+=yes;counts[4]+=shorter;
    }
};
static Packet packets[4];
static inline void screen(int dir,const int* code,const int* position){
    Vec sums{};
    for(int k:active)sums+=cost[k][position[k]];
    auto pass=sums>=minimums;
    Wide flag[2];
    __builtin_memcpy(flag,&pass,sizeof(pass));
    if((flag[0]|flag[1])==0)return;
    for(int i=0;i<8;i++)if(pass[i])
        packets[i/2].test(i%2,sums[i]-needed[i],code,position,out[4*(i/2)+2*dir+i%2],needed[i]);
}
int main(){
    unsigned state;
    Wide size;
    cin>>state>>size;
    for(int x=0;x<82;x++){
        for(int side=0;side<2;side++){
            int u=min(80,x),t[4];
            for(int j=0;j<4;j++){t[side?j:3-j]=u%3;u/=3;}
            bool a=t[0]==2,b=t[1]==2,c=t[2]==2,d=t[3]==2;
            tab[side][x]={a&&b&&c,a&&b,c&&d,b&&c&&d,d,a};
        }
        if(tab[0][x].b||tab[0][x].c)active.push_back(x);
    }
    assert(active.size()==18);
    for(int k=0;k<4;k++)packets[k].read(k);
    assert(cin);
    unsigned seq[8192+81];
    for(Wide base=0;base<size;base+=8192){
        if(clock()>1600.*CLOCKS_PER_SEC)return 3;
        int n=min<Wide>(8192,size-base);
        for(int j=0;j<n+80;j++){
            seq[j]=state;
            state=Wide(state)*1407677000%P;
        }
        state=seq[n];
        for(int j=0;j<n;j++){
            int inv[82],q[82];
            for(int k=0;k<82;k++)inv[k]=k;
            for(int k=1;k<82;k++){
                int a=(2*Wide(k)*seq[j+k-1]+P)/(2*P);
                swap(inv[k],inv[a]);
            }
            for(int k=0;k<82;k++)q[inv[k]]=k;
            screen(0,inv,q);screen(1,q,inv);
        }
    }
    for(auto &a:out){
        for(auto item:a)cout<<item<<" ";
        cout<<"\n";
    }
    cerr<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
