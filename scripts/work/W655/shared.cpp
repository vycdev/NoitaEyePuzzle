#include "greedy.inc"
#include <map>
#include <set>
#include <sstream>
int chooseX[9],length_now;
Long prefix_count,passed,total,visited;
int alphabet=0x3ffffff;
// Legality of the competing language depends only on the path to its cutoff.
#ifndef DIRECT
Bits edge;
map<Bits,Bits> legal;
Bits ranks29(Bits flags){
    flags&=edge;
    auto it=legal.find(flags);
    if(it!=legal.end())return it->second;
    Bits mask=0;
    for(int y=0;y<29;y++)mask|=Bits(1)<<encode(flags,y);
    return legal[flags]=mask;
}
#endif
int survivors(){
    prefix_count++;
    if(!(prefix_count%8192) && clock()>600.*CLOCKS_PER_SEC)throw runtime_error("time");
    int mask=alphabet;
    for(int k=N-1;k>=0;k--){
        int z[9];
        Bits s=0;
        for(int t=1;t<length_now;t++){
            int x=chooseX[t];
            z[t]=encode(s,x);
            s^=delta[k][t][x];
        }
        for(int j=N-1;j>=0;j--)if(j!=k){
            Bits r=0;
            int t;
            for(t=1;t<length_now;t++){
                int y=decode(r,z[t]);
                if(y>=29)break;
                r^=delta[j][t][y];
            }
            if(t<length_now)continue;
#ifdef DIRECT
            if((s^r)>>41&1)continue;
            for(int m=mask;m;m&=m-1){
                int x=__builtin_ctz(m);
                if(decode(r,encode(s,x))<29)mask^=1<<x;
            }
#else
            if((s^r)&1)continue;
            Bits allowed=ranks29(r);
            for(int m=mask;m;m&=m-1){
                int x=__builtin_ctz(m);
                if((allowed>>encode(s,x))&1)mask^=1<<x;
            }
#endif
            if(!mask)return 0;
        }
    }
    return mask;
}
using Pattern=array<int,7>;
void enumerate(int t,Pattern sig){
    if(!(++visited%65536) && clock()>600.*CLOCKS_PER_SEC)throw runtime_error("time");
    if(t==length_now){
        int m=survivors();
        if(m){
            if(!total){
                example.clear();
                for(int u=1;u<t;u++)example.push_back('A'+chooseX[u]);
                example.push_back('A'+__builtin_ctz(m));
            }
            total+=__builtin_popcount(m);
        }
        return;
    }
    for(int x=0;x<26;x++){
        Pattern next;
        int limit=1<<(length_now-t-1);
        bool ok=true;
        for(int m=2;m<=8;m++){
            int id=2*sig[m-2]+((x+t)%m==0);
            next[m-2]=id;
            if(m-1>limit){
                int bucket=1;
                for(int j=0;j<m-2;j++)bucket+=next[j]==id;
                if(bucket>limit){ok=false;break;}
            }
        }
        if(ok){chooseX[t]=x;enumerate(t+1,next);}
    }
}
int main(){
    for(int b=1;b<=8;b++)for(int a=1;a<=min(b+1,8);a++)keys.emplace_back(a,b);
    setup();
#ifndef DIRECT
    // Reversing any node wholly inside or outside [0,29) leaves its set fixed.
    // Use all nodes on the common path to 28 and 29, inclusive of their LCA.
    for(int u=0;u<87;u++){
        Bits flag=Bits(1)<<u;
        for(int i=0;i<29;i++)if(encode(flag,i)>=29)edge|=flag;
    }
#endif
    unsigned long long seed;cin>>seed;
    greedy(seed);
    for(length_now=1;length_now<=8;length_now++){
        prefix_count=total=visited=0;
        try{enumerate(1,{});}
        catch(runtime_error& e){cout<<"cap "<<length_now<<" "<<prefix_count<<endl;break;}
        cout<<length_now<<" "<<prefix_count<<" "<<total<<" "<<example<<endl;
        if(total)break;
    }
    cerr<<"cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
}
