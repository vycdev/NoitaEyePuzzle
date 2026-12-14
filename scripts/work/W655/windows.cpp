// Two ways to translate a development window into the coordinates of a rival.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <string>
#include <utility>
#include <vector>
using namespace std;
using Long=long long;
using Bits=__uint128_t;
constexpr int N=43, P=20723265;
int cost[2][29*29*29*29];
int lens[]={98,101,102,113,117,118,119,123,136};
int logcost(int l,int a,int b,int c,int d){
    if(max({a,b,c,d})>=29)return P;
    return cost[l][((a*29+b)*29+c)*29+d];
}
vector<pair<int,int>> keys;
Bits delta[N][136][82];
#ifdef DIRECT
// Internal nodes numbered by original midpoint. No local lookup tables.
void setup(){
    for(int k=0;k<N;k++)for(int t=1;t<=135;t++)for(int x=0;x<82;x++){
        auto [a,b]=keys[k];
        int i=0,j=82;
        for(int d=0;j-i>1;d++){
            int m=(i+j)/2;
            if((x+t+a*d)%(b+1)==0)delta[k][t][x]|=Bits(1)<<m;
            if(x<m)j=m;else i=m;
        }
    }
}
inline int encode(Bits s,int x){
    int i=0,j=82,z=0;
    while(j-i>1){
        int m=(i+j)/2;
        bool f=(s>>m)&1;
        if(x<m){if(f)z+=j-m;j=m;}
        else{if(!f)z+=m-i;i=m;}
    }
    return z;
}
inline int decode(Bits s,int z){
    int start=0,n=82;
    while(n>1){
        int left=n/2;
        bool rev=(s>>(start+left))&1;
        int take=rev?n-left:left;
        bool second=z>=take;
        if(second)z-=take;
        if(second!=rev){start+=left;n-=left;}else n=left;
    }
    return start;
}
#else
// The top seven switches reorder eight contiguous groups. Simulate every
// local order inside a group once. Pack local flags into ten-bit fields.
struct Address {unsigned char g,j;};
Address outer[128][82];
int base[128][8],group[82],inv[8][1024][11],pos[82][1024];
vector<int> arrange(int i,int n,int level,int bits,int &counter,int offset){
    if(n==1 || level==0)return {i};
    int bit=counter++;
    if(!bits)for(int x=i;x<i+n;x++)for(int k=0;k<N;k++){
        auto [a,b]=keys[k];
        int d=(offset?3:0)+(offset?4:3)-level;
        for(int t=1;t<=135;t++)if((x+t+a*d)%(b+1)==0)
            delta[k][t][x]|=Bits(1)<<(offset+bit);
    }
    auto l=arrange(i,n/2,level-1,bits,counter,offset);
    auto r=arrange(i+n/2,n-n/2,level-1,bits,counter,offset);
    if((bits>>bit)&1)swap(l,r);
    l.insert(l.end(),r.begin(),r.end());
    return l;
}
void setup(){
    int q=0;
    auto starts=arrange(0,82,3,0,q,0);
    starts.push_back(82);
    for(int s=0;s<128;s++){
        q=0;
        auto order=arrange(0,82,3,s,q,0);
        int z=0;
        for(int i:order){
            int g=find(starts.begin(),starts.end(),i)-starts.begin();
            base[s][g]=z;
            for(int j=0;j<starts[g+1]-i;j++)outer[s][z++]={(unsigned char)g,(unsigned char)j};
        }
        assert(z==82);
    }
    for(int g=0;g<8;g++)for(int s=0;s<1024;s++){
        q=0;
        auto v=arrange(starts[g],starts[g+1]-starts[g],4,s,q,7+10*g);
        for(int j=0;j<(int)v.size();j++){
            group[v[j]]=g;
            inv[g][s][j]=v[j];
            pos[v[j]][s]=j;
        }
    }
}
inline int encode(Bits s,int x){
    int g=group[x];
    return base[s&127][g]+pos[x][(s>>(7+10*g))&1023];
}
inline int decode(Bits s,int z){
    auto [g,j]=outer[s&127][z];
    return inv[g][(s>>(7+10*g))&1023][j];
}
#endif
struct Summary {
    Long wrong[99]{},bad[99]{},refined[9]{},weak[9]{},steps=0;
    Long worst[9]{};
    int index[9]{},runo[9]{};
    int latest[2]{},wi[2]{},wr[2]{};
    Summary(){fill(worst,worst+9,-10000);}
} stats[N][N];
void inspect(int lang,int r,int i,int m,int *x,int *z,int k,int j,Long *truecost){
    Summary &s=stats[k][j];
    Bits state=0;
    int y[136]{},wrong=98,bad=98,last=-10,pen=0,t=1;
    for(;t<m;t++){
        int v=decode(state,z[t]);
        state^=delta[j][t][v];
        y[t]=v;
        if(v!=x[t] && t<wrong)wrong=t;
        if(v>=29){
            if(t<bad)bad=t;
            last=t;
        }
        if(t>=3 && t-last<=3)pen++;
        if(t<=97 && pen*Long(P)>=truecost[m-1]+10000)break;
    }
    s.steps+=min(t,m-1);
    s.wrong[wrong]++;s.bad[bad]++;
    for(int h=0;h<2;h++){
        int delay=h?bad:wrong;
        if(delay>s.latest[h]){s.latest[h]=delay;s.wi[h]=i;s.wr[h]=r;}
    }
    if(t<m)return;
    Long v[2]={P,P};
    for(int l=0;l<2;l++)for(int h=0;h<29;h++)
        v[l]=min(v[l],Long(logcost(l,h,y[1],y[2],y[3])));
    int u=0;
    for(t=4;t<m;t++){
        for(int l=0;l<2;l++)v[l]+=logcost(l,y[t-3],y[t-2],y[t-1],y[t]);
        if(t+1!=lens[u])continue;
        Long diff=truecost[t]-min(v[0],v[1]);
        s.refined[u]++;
        if(diff>-10000)s.weak[u]++;
        if(diff>s.worst[u]){s.worst[u]=diff;s.index[u]=i;s.runo[u]=r;}
        u++;
    }
}
int main(){
    for(int b=1;b<=8;b++)for(int a=1;a<=min(8,b+1);a++)keys.emplace_back(a,b);
    assert(keys.size()==N);
    setup();
    for(auto &l:cost)for(int &v:l)cin>>v;
    string name,str;
    int r;
    while(cin>>name>>r>>str){
        int l=name=="FI";
        vector<int> text;
        for(char c:str)text.push_back(c-'A');
        for(int i=0;i+98<=(int)text.size();i++){
            int *x=&text[i],z[136],m=0;
            for(int n:lens)if(i+n<=(int)text.size())m=n;
            Long truecost[136]{};
            for(int t=3;t<m;t++)truecost[t]=truecost[t-1]+1+logcost(l,x[t-3],x[t-2],x[t-1],x[t]);
            for(int k=0;k<N;k++){
                Bits s=0;
                for(int t=1;t<m;t++){z[t]=encode(s,x[t]);s^=delta[k][t][x[t]];}
                for(int j=0;j<N;j++)if(j!=k)inspect(l,r,i,m,x,z,k,j,truecost);
            }
            if(i%128==0 && clock()>1800.*CLOCKS_PER_SEC)return 2;
        }
        cerr<<name<<" "<<r<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
        if(r!=20 && r!=25)continue;
        for(int k=0;k<N;k++)for(int j=0;j<N;j++)if(k!=j){
            auto &s=stats[k][j];
            cout<<name<<" "<<r<<" "<<k<<" "<<j<<" "<<s.steps;
            for(auto &a:{s.wrong,s.bad})for(int t=1;t<=98;t++)cout<<" "<<a[t];
            for(int h=0;h<2;h++)cout<<" "<<s.latest[h]<<" "<<s.wr[h]<<" "<<s.wi[h];
            for(int u=0;u<9;u++)cout<<" "<<s.refined[u]<<" "<<s.weak[u]<<" "<<s.worst[u]<<" "<<s.runo[u]<<" "<<s.index[u];
            cout<<"\n";
            s=Summary();
        }
        cout.flush();
    }
    return 0;
}
