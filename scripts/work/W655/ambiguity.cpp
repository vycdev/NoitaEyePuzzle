#define main census_main
#include "windows.cpp"
#undef main
#include <random>
#include <stdexcept>
int p,q,visits;
int freq[83],missing;
int sizes[]={98,102,117,101,136,123,118,119,113};
int wire[9][136];
mt19937_64 rng;
struct Choice {int w,x,y;};
bool walk(int i,int t,Bits a,Bits b){
    Choice options[26];
    int count=0;
    for(int x=0;x<26;x++){
        int z=encode(a,x);
        int y=decode(b,z);
        if(y>=26 || ((x==y)!=(t==1)))continue;
        if(t+1<sizes[i] && (((a^delta[p][t][x])^(b^delta[q][t][y]))&1))continue;
        int w=(z+17*t)%82;
        w+=w>=wire[i][t-1];
        options[count++]={w,x,y};
    }
    for(int j=count;j>1;j--)swap(options[j-1],options[rng()%j]);
    for(int old=0;old<=1;old++)for(int j=0;j<count;j++){
        auto [w,x,y]=options[j];
        if((freq[w]>0)!=old)continue;
        if(++visits>100000)throw runtime_error("cap");
        wire[i][t]=w;
        if(!freq[w]++)missing--;
        if(t+1<sizes[i]){
            if(walk(i,t+1,a^delta[p][t][x],b^delta[q][t][y]))return true;
        }else if(i==8){
            if(!missing)return true;
        }else if(walk(i+1,1,0,0))return true;
        if(!--freq[w])missing++;
    }
    return false;
}
int main(){
    for(int b=1;b<=8;b++)for(int a=1;a<=min(8,b+1);a++)keys.emplace_back(a,b);
    setup();
    unsigned long long seed;
    while(cin>>p>>q>>seed){
        rng.seed(seed);
        fill(freq,freq+83,0);
        freq[66]=1;
        missing=82;
        visits=0;
        for(auto &row:wire)row[0]=66;
        cout<<p<<" "<<q;
        try{
            bool ok=walk(0,1,0,0);
            cout<<" "<<visits<<" "<<ok;
            if(ok)for(int i=0;i<9;i++)for(int t=0;t<sizes[i];t++)cout<<" "<<wire[i][t];
        }catch(runtime_error &e){cout<<" "<<visits-1<<" cap";}
        cout<<"\n";
    }
}
