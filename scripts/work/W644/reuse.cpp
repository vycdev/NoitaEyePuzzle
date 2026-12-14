#define ARCS_LIBRARY
#include "arcs.cpp"
using Lane=short __attribute__((ext_vector_type(8)));
using Set83=__uint128_t;
Set83 pool,rel[83];
uint64_t anchorMask[83];
int palette[41],other[8],active[136][9],lengths[136];
Lane bank[148];
int differences[136][9];
void prepare(){
    int k=0;
    for(int i=0;i<9;i++)if(i!=longest)other[k++]=i;
    for(int t=0;t<panels[longest].n;t++){
        int n=0;
        for(int i=0;i<9;i++)if(t<panels[i].n)active[t][n++]=i;
        lengths[t]=n;
        for(int j=0;j<8;j++){
            int i=other[j];
            bank[t+12][j]=mod(panels[i].y[t]-panels[longest].y[t]);
        }
    }
    // Differences relative to every possible reference will instead
    // be accumulated from raw observations during reverse verification.
}
inline Lane correct(Lane z){
    z+=(z<0)&Lane(166);
    z-=(z>=83)&Lane(83);
    return z;
}
inline bool compatible(Lane z,int t){
    Set83 m=pool;
    if(t<97){
        for(int i=0;i<8;i++)m&=rel[z[i]];
    }else{
        for(int i=0;i<8;i++)if(t<panels[other[i]].n)m&=rel[z[i]];
    }
    return m!=0;
}
// Expand the one required difference backwards into a weighted sum of wire
// differences. Use the first live panel as reference and a 41-bit relation.
bool reverseCheck(int t,const int* a,const int* b,int s,bool plain){
    int weights[148]{};
    weights[12+t]=1;
    int values[9]{};
    int ref=active[t][0];
    for(int i=t;i>=0;i--){
        int w=weights[12+i]%83;
        if(!w)continue;
        if(plain || i==t){
            weights[i+12-a[i%5]]-=w;
            weights[i+12-b[i%5]]-=s*w;
        }
        for(int k=1;k<lengths[t];k++){
            int j=active[t][k];
            values[k]+=w*(panels[j].y[i]-panels[ref].y[i]);
        }
    }
    uint64_t bits=(1ull<<41)-1;
    for(int k=1;k<lengths[t];k++)bits&=anchorMask[(values[k]%83+83)%83];
    return bits!=0;
}
int test(const int* a,const int* b,int sign,bool plain){
    Lane history[148];
    fill(history,history+12,Lane(0));
    const Lane* h=plain?history:bank;
    for(int t=0;t<panels[longest].n;t++){
        Lane v=bank[12+t]-h[12+t-a[t%5]]-Lane((short)sign)*h[12+t-b[t%5]];
        history[12+t]=correct(v);
        if(!compatible(history[12+t],t)){
            assert(!reverseCheck(t,a,b,sign,plain));
            return t;
        }
    }
    for(int t=0;t<panels[longest].n;t++)assert(reverseCheck(t,a,b,sign,plain));
    return -1;
}
void wire(){
    for(int phase=0;phase<5;phase++){
        int count=0;
        for(int a=1;a<=12;a++)for(int b=1;b<=12;b++)for(int s:{1,-1}){
            int u[5],v[5];
            fill(u,u+5,a);fill(v,v+5,b);
            bool pass=true,check=true;
            for(int t=phase;t<panels[longest].n;t+=5){
                Lane z=correct(bank[12+t]-bank[12+t-a]-Lane((short)s)*bank[12+t-b]);
                pass&=compatible(z,t);
            }
            for(int t=phase+5*((panels[longest].n-phase-1)/5);t>=0;t-=5)
                check&=reverseCheck(t,u,v,s,false);
            assert(pass==check);
            count+=pass;
        }
        cout<<count<<" ";
    }
    cout<<endl;
}
#ifndef REUSE_LIBRARY
int main(int argc,char** argv){
    for(auto& x:palette){cin>>x;pool|=Set83(1)<<x;}
    for(int i=0;i<41;i++)for(int j=0;j<41;j++){
        rel[mod(palette[j]-palette[i])]|=Set83(1)<<palette[i];
        anchorMask[(palette[i]+83-palette[j])%83]|=1ull<<j;
    }
    if(argc>1){
        int n;cin>>n;
        while(n--){
            int p,s,a[5],b[5];
            cin>>p>>s;
            for(int& v:a)cin>>v;
            for(int& v:b)cin>>v;
            readpkt();prepare();
            cout<<test(a,b,s,p)<<"\n";
        }
        return 0;
    }
    auto start=chrono::steady_clock::now();
    auto elapsed=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count();};
    readpkt();prepare();wire();
    for(int origin=0;origin<12;origin++){
        int hits[3]{},latest=-1;
        int a[5],b[5];
        int A[]={3,4,7,9},B[]={0,4,5,8,11};
        for(int id=0;id<3200000;id++){
            if(id%4096==0 && elapsed()>=1650){
                cerr<<"cap "<<origin<<" "<<id<<" "<<elapsed()<<endl;
                return 0;
            }
            int q=id;
            for(int j=4;j>=0;j--){
                b[j]=1+(B[q%5]+12-origin)%12;q/=5;
                a[j]=1+(A[q%4]+12-origin)%12;q/=4;
            }
            for(int mode=0;mode<3;mode++){
                int bad=test(mode==2?b:a,mode==2?a:b,mode==0?1:-1,true);
                hits[mode]+=bad<0;
                latest=max(latest,bad);
            }
        }
        cout<<origin<<" "<<hits[0]<<" "<<hits[1]<<" "<<hits[2]<<" "<<latest<<" "<<elapsed()<<endl;
    }
}
#endif
