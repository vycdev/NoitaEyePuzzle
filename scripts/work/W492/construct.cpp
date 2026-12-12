// Search only for complete positive certificates, never refute.
// State in co-rotating coordinates. Site s at time t is (s+t)%83.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <cmath>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
constexpr int N=83,A=27,L=128;
mt19937 rng;
bool refined;
int draw(int n){return uint64_t(rng())*n>>32;}
int mod(int s){return (s+N*2)%N;}
struct Row{
    int len=0, s[4]={};
    void change(){
        if(!len || !draw(12)){
            len=draw(5)==0?0:draw(6)==0?3:4;
            for(int i=0;i<len;i++) do{s[i]=draw(N);}while(find(s,s+i,s[i])!=s+i);
        } else {
            int k=draw(len),v=draw(N);
            int *p=find(s,s+len,v);
            if(p==s+len)s[k]=v;
            else swap(*p,s[k]);
        }
    }
    void apply(int *g,int *pos,int t)const{
        if(!len)return;
        int i=mod(s[0]-t),j=mod(s[1]-t),k=mod(s[2]-t);
        swap(g[i],g[j]);
        if(len==3){swap(g[i],g[k]);pos[g[i]]=i;}
        else{int l=mod(s[3]-t);swap(g[k],g[l]);pos[g[l]]=l;}
        pos[g[i]]=i;pos[g[j]]=j;pos[g[k]]=k;
    }
    int inverse(int x) const {
        for(int i=0;i<len;i++) if(s[i]==x) return s[len==4?i^1:(i+2)%3];
        return x;
    }
};
int length_[2],prefix[2],glyph[2][L],mask,banks;
vector<int> spare[2];
int fixed_[2][L];
struct Trace{
    int at[2][L],cost;
    unsigned named[2][N],active[2];
    int any[2][N];
};
struct State{
    int reset[N],letter[2][L];
    Row moves[2][A];
    void init(){
        for(int i=0;i<N;i++)reset[i]=i;
        shuffle(reset,reset+N,rng);
        for(int h=0;h<2;h++)copy_n(fixed_[h],L,letter[h]);
        for(int b=0;b<banks;b++){
            auto &v=spare[b];
            shuffle(v.begin(),v.end(),rng);
            int n=draw(int(v.size())+1);
            for(int i=0;i<n;i++){
                int h=mask?b:draw(2),t;
                do{t=draw(prefix[h]);}while(letter[h][t]>=0);
                letter[h][t]=v[i];
                moves[b][v[i]].change();
            }
        }
    }
    void eval(Trace &z)const{
        z.cost=0;
        for(int b=0;b<banks;b++){
            fill_n(z.named[b],N,0u);fill_n(z.any[b],N,0);z.active[b]=0;
            for(int a=0;a<A;a++) if(moves[b][a].len)z.active[b]|=1u<<a;
        }
        for(int h=0;h<2;h++){
            int b=h&mask,g[N],pos[N];
            for(int i=0;i<N;i++)pos[reset[i]]=i,g[i]=reset[i];
            for(int t=0;t<length_[h];t++){
                int s=z.at[h][t]=mod(pos[glyph[h][t]]+t),a=letter[h][t];
                if(a<0)z.any[b][s]++;
                else{
                    z.named[b][s]|=1u<<a;
                    moves[b][a].apply(g,pos,t+1);
                }
            }
        }
        for(int b=0;b<banks;b++){
            unsigned seen=0;int used=0;
            for(int s=0;s<N;s++){
                unsigned u=z.named[b][s];
                used+=(u||z.any[b][s]);
                if(!u)continue;
                z.cost+=5*__builtin_popcount(u&seen)+5*(__builtin_popcount(u)-1);
                if(z.any[b][s]&&(u&z.active[b]))z.cost+=4;
                seen|=u;
            }
            z.cost+=2*max(0,used-A);
        }
    }
    int source(int h,int t,int slot)const{
        for(int i=t-1;i>=0;i--){
            int a=letter[h][i];
            if(a>=0)slot=moves[h&mask][a].inverse(slot);
            slot=slot==0?N-1:slot-1;
        }
        return slot;
    }
    void route(const Trace &z,int h,int t){
        if(!t)return;
        int b=h&mask, a=letter[h][t],x=z.at[h][t],y=draw(N);
        // Prefer a second observation of this same letter.
        if(a>=0){
            int f=mask?h:draw(2);
            int k=draw(length_[f]);
            for(int j=0;j<length_[f];j++){
                k=(k+1)%length_[f];
                if(letter[f][k]==a && z.at[f][k]!=x){y=z.at[f][k];break;}
            }
        }else{
            for(int j=0;j<10;j++){
                if((z.named[b][y]||z.any[b][y])&&!(z.named[b][y]&z.active[b]))break;
                y=draw(N);
            }
        }
        if(x==y)return;
        int k=draw(t);
        for(int i=0;i<8 && letter[h][k]<0;i++) k=draw(t);
        if(letter[h][k]<0)return;
        for(int i=t-1;i>k;i--){
            int c=letter[h][i];
            if(c>=0){x=moves[b][c].inverse(x);y=moves[b][c].inverse(y);}
            x=mod(x-1);y=mod(y-1);
        }
        Row &r=moves[b][letter[h][k]];
        int u=r.inverse(x);
        if(u==y){r.change();return;}
        int v=-1,w=-1;
        if(r.len==4){
            int p=draw(2)*2;
            for(int i:{p,2-p}){
                if(r.s[i]!=u&&r.s[i]!=y&&r.s[i+1]!=u&&r.s[i+1]!=y){
                    v=r.s[i];w=r.s[i+1];break;
                }
            }
        }
        if(v<0)do{v=draw(N);}while(v==u||v==y);
        if(w<0)do{w=draw(N);}while(w==u||w==y||w==v);
        r=Row{4,{u,y,v,w}};
    }
    void mutate(const Trace &z){
        int h=draw(2),b=h&mask,t=draw(length_[h]),a=letter[h][t];
        if(refined && draw(3)==0){route(z,h,t);return;}
        int u=draw(100);
        if(u<13)swap(reset[draw(N)],reset[draw(N)]);
        else if(u<42){
            int s=z.at[h][t],d=draw(N);
            if(a>=0){
                int f=mask?h:draw(2),j=draw(length_[f]);
                for(int i=0;i<length_[f];i++){
                    j=(j+1)%length_[f];
                    if(letter[f][j]==a && z.at[f][j]!=s){d=z.at[f][j];break;}
                }
            }else{
                for(int i=0;i<12;i++){
                    if((z.any[b][d]||z.named[b][d]) && !(z.active[b]&z.named[b][d]))break;
                    d=draw(N);
                }
            }
            swap(reset[source(h,t,s)],reset[source(h,t,d)]);
        }else if(u<81){
            if(a<0||draw(2)){
                int f=mask?h:draw(2);
                for(int i=0;i<8;i++){
                    a=letter[f][draw(length_[f])];
                    if(a>=0&&moves[b][a].len)break;
                }
            }
            if(a>=0)moves[b][a].change();
        }else{
            int i=draw(prefix[h]);
            auto &v=spare[b];
            int x=v[draw(int(v.size()))];
            int f=mask?h:draw(2);
            if(u<87)swap(letter[h][i],letter[f][draw(prefix[f])]);
            else if(u<94){
                int q=draw(N);
                if(z.named[b][q])letter[h][i]=__builtin_ctz(z.named[b][q]);
                else letter[h][i]=-1;
            }else{
                // Move a spare event or create a new one.
                for(int j=0;j<2;j++) if((j&mask)==b)
                    for(int k=0;k<prefix[j];k++) if(letter[j][k]==x)letter[j][k]=-1;
                if(draw(4))letter[h][i]=x;
                if(!moves[b][x].len)moves[b][x].change();
            }
        }
    }
    void dump()const{
        for(int x:reset)cout<<x<<' ';
        for(int h=0;h<2;h++)for(int t=0;t<length_[h];t++)cout<<letter[h][t]<<' ';
        for(int b=0;b<banks;b++)for(auto &r:moves[b]){
            cout<<r.len<<' ';
            for(int i=0;i<r.len;i++)cout<<r.s[i]<<' ';
        }
        cout<<'\n';
    }
};
int main(int argc,char **argv){
    refined=argc>4;double budget=atof(argv[1]);mask=atoi(argv[2]);banks=mask+1;rng.seed(atoi(argv[3]));
    for(int h=0;h<2;h++){
        cin>>length_[h]>>prefix[h];assert(length_[h]<L);
        for(int i=0;i<length_[h];i++)cin>>glyph[h][i];
        for(int i=0;i<length_[h];i++)cin>>fixed_[h][i];
    }
    for(int b=0;b<banks;b++)for(int a=0;a<A;a++){
        bool used=false;
        for(int h=0;h<2;h++)if((h&mask)==b)
            for(int t=prefix[h];t<length_[h];t++)used|=fixed_[h][t]==a;
        if(!used)spare[b].push_back(a);
    }
    auto cpu=[](){return double(clock())/CLOCKS_PER_SEC;};
    int best=10000,stages=0;long long calls=0;
    State win;
    while(cpu()<budget&&best){
        State cur{};cur.init(); Trace z{};cur.eval(z);
        bool retry=refined&&stages%5!=0;
        if(retry){cur=win;cur.eval(z);}
        int period=refined?400000:250000;
        for(int i=0;i<period&&best;i++){
            if(!(i%2048)&&cpu()>=budget)break;
            double temp=refined?(retry?0.80+0.18*(stages%4):2.3)*exp(-1.5*i/period):2.2*exp(-2.6*i/period);
            State trial=cur;
            trial.mutate(z);
            Trace next{};
            trial.eval(next);calls++;
            int diff=next.cost-z.cost;
            if(diff<=0||rng()<4294967296.*exp(-diff/temp)){
                cur=trial;z=next;
                if(z.cost<best){best=z.cost;win=cur;}
            }
        }
        stages++;
    }
    cout<<best<<' '<<calls<<' '<<stages<<' '<<cpu()<<'\n';
    win.dump();
}
