// Second traversal. Rebuild from glyphs. For each phase bucket values by their
// first matching clock and combine buckets by minimum. No scan of a candidate
// word's individual letters in the recursion.
#include "breaks.hpp"
constexpr int NONE=33;
static int pm(int s){
    int u=(s%127773)*16807-(s/127773)*2836;
    return u<0?u+P:u;
}
static int rank_shift(int m,int s){
    U a=U(m-1)*s;
    return int(a/P)+(a%P>P/2);
}
struct Inverse:Tally{
#ifdef W749_EDIT
    int exception;
#endif
    struct Site{
        int a[33];
        bool terminal;
        Bits later[34][MAXD];
        unsigned char hit[MAXD][82];
        int value[33];
        U viable;
    };
    Site sites[9][200];
    int base[MAXD];
    Bits sets[MAXD];
    U phase[MAXD];
    void make(){
        const auto&t=*data;
        for(int p=0;p<t.n;p++){
            auto &b=t.p[order[p]];
            for(int start=0;start<b.n;start++){
                Site &s=sites[p][start];
                int len=min(b.n-start,t.w+1), state=t.stop;
                s.terminal=len<=t.w;
                s.viable=0;
                for(int r=0;r<d;r++){
                    fill_n(s.hit[r],t.m,NONE);
                    s.later[0][r]=bit(t.m)-1;
                }
                for(int j=0;j<len;j++){
                    int u=pm(state);
                    int a=(b.y[start+j]+t.m-rank_shift(t.m,u))%t.m;
                    s.a[j]=a;
#ifdef W749_EDIT
                    int r=j%(d-1),v=(a+t.m*33-step*(j/(d-1)))%t.m;
                    if(j==exception){r=d-1;v=a;}
#else
                    int r=j%d,v=(a+t.m*33-step*(j/d))%t.m;
#endif
                    s.value[j]=v;
                    copy_n(s.later[j],d,s.later[j+1]);
                    if(s.hit[r][v]==NONE){
                        s.hit[r][v]=j;
                        s.later[j+1][r]^=bit(v);
                        if(j)s.viable|=U(1)<<j;
                    }
                    int z=b.z[start+j];
                    state=(t.mul?U(u)*z:U(u)+z)%P;
                    if(!state){
                        len=j+1;s.terminal=false;
                    }
                }
                if(len<NONE)copy_n(s.later[len],d,s.later[NONE]);
            }
        }
    }
    void book(const vector<vector<int>>& dict){
        for(int sp=0;sp<82;sp++)for(size_t wi=0;wi<dict.size();wi++){
            const auto&w=dict[wi];
            visits++;
            for(int p=0;p<data->n;p++){
                const auto& b=data->p[order[p]];
                int s=data->stop,j=0,i=0;
                for(;i<b.n;i++){
                    int u=pm(s);
                    int x=(b.y[i]+164-rank_shift(82,u)-w[j%w.size()]%82)%82;
                    if(x==sp){
                        if(j==0)break;
                        j=0;s=data->stop;
                    }else{
                        if(++j>32)break;
                        s=(data->mul?U(u)*b.z[i]:U(u)+b.z[i])%P;
                        if(!s)break;
                    }
                }
                if(i!=b.n)break;
                pass[p].single(wi*82+sp);
            }
        }
    }
    void search(){
        make();
        for(int r=0;r<d;r++){
            sets[r]=bit(data->m)-1;
            phase[r]=0;
#ifdef W749_EDIT
            if(r==d-1)phase[r]=U(1)<<exception;
            else for(int j=r;j<=data->w;j+=d-1)if(j!=exception)phase[r]|=U(1)<<j;
#else
            for(int j=r;j<=data->w;j+=d)phase[r]|=U(1)<<j;
#endif
        }
        go(0,0,(1<<d)-1,(U(1)<<(data->w+1))-1);
    }
    void reached(int p,int left){
        U vol=1;
        for(int m=left;m;m&=m-1)vol*=pop(sets[__builtin_ctz(m)]);
        U sum=0;
        for(int r=0;r<d;r++){
            if(left>>r&1){
                U s=0;
                for(Bits t=sets[r];t;t&=t-1)s+=low(t);
                sum+=s*(vol/pop(sets[r]))*strides[r];
            }else sum+=vol*base[r]*strides[r];
        }
        pass[p].n+=vol;
        pass[p].sum+=sum;
    }
    void go(int p,int pos,int left,U freeclocks){
        poll();
        while(p<data->n){
            if(pos==data->p[order[p]].n){reached(p,left);p++;pos=0;continue;}
            const Site &s=sites[p][pos];
            int j=NONE;
            for(int m=((1<<d)-1)^left;m;m&=m-1){
                int r=__builtin_ctz(m);
                j=min(j,int(s.hit[r][base[r]]));
            }
            if(j==0)return;
            if(!left){
                if(j<NONE)pos+=j+1;
                else if(s.terminal)pos=data->p[order[p]].n;
                else return;
                continue;
            }
            U options=s.viable&freeclocks&((U(1)<<j)-1);
            // Branch j: no unassigned phase may beat a fixed hit, or
            // all phases must miss for an unterminated word.
            if(j!=NONE || s.terminal)options|=U(1)<<j;
            Bits original[MAXD];
            for(int m=left;m;m&=m-1){
                int r=__builtin_ctz(m);original[r]=sets[r];
            }
            while(options){
                int k=63-__builtin_clzll(options);
                options^=U(1)<<k;
                int next=left;
                U clocks=freeclocks;
                if(k!=j){
#ifdef W749_EDIT
                    int r=k==exception?d-1:k%(d-1),v=s.value[k];
#else
                    int r=k%d,v=s.value[k];
#endif
                    if(!(original[r]&bit(v)))continue;
                    base[r]=v;
                    clocks^=phase[r];next^=1<<r;
                }
                bool valid=true;
                for(int m=next;m;m&=m-1){
                    int r=__builtin_ctz(m);
                    if(!(sets[r]=original[r]&s.later[k][r])){valid=false;break;}
                }
                if(valid)go(p,k==NONE?data->p[order[p]].n:pos+k+1,next,clocks);
            }
            for(int m=left;m;m&=m-1){
                int r=__builtin_ctz(m);sets[r]=original[r];
            }
            return;
        }
    }
};
#ifdef W749_EDIT
#include "one.hpp"
int main(int argc,char**argv){return one<Inverse>(true,argc,argv);}
#else
int main(int argc,char**argv){return driver<Inverse>(true,argc,argv);}
#endif
