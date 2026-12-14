// Independent event traversal. Group all 82 choices of the absolute space coordinate:
// until its first appearance a translation sees the same absolute positions as every
// other remaining translation. After it branches off, read the suffix individually.
#include "long.hpp"
struct Scan{
    alignas(64) Mask members[164];
    int n, len[200], raw[200][200];
    unsigned char a[200][200];
    void init(const Packet&t,const Panel&p){
        assert(t.m==82);
        n=p.n;
        for(int i=0;i<164;i++)members[i]=Mask(1)<<(i%82);
        for(int start=0;start<n;start++){
            int state=t.stop;
            len[start]=n-start;
            for(int j=0;j<len[start];j++){
                int u=16807*(state%127773)-2836*(state/127773);
                if(u<0)u+=P;
                int g=p.g[start+j], prev=start+j?p.g[start+j-1]:t.prev;
                int y=0;
                for(int pos=0;t.deck[pos]!=g;pos++)y+=t.deck[pos]!=prev;
                int off=(U(162)*u+P)/(2ULL*P);
                raw[start][j]=(82+y-off)%82;
                int z=1+(t.slot?t.index[g]:g);
                state=(t.mul?U(u)*z:U(u)+z)%P;
                if(!state){
                    len[start]=j+1;
                    raw[start][j]+=82;  // fault marker
                }
            }
        }
    }
    bool fault(int t)const{return raw[t][len[t]-1]>=82;}
    template<int D>
    inline int suffix(int start, const int *k, Mask space, Mask seen){
        while(start<n){
            auto *row=a[start];
            const int end=len[start];
            int j=0;
            while(j+D<=end){
#pragma clang loop unroll(full)
                for(int r=0;r<D;r++){
                    Mask v=members[row[j+r]-k[r]];
                    if(v&space){start+=j+r+1;goto reset;}
                    seen|=v;
                }
                j+=D;
            }
            for(int r=0;j<end;++j,++r){
                Mask v=members[row[j]-k[r]];
                if(v&space){start+=j+1;goto reset;}
                seen|=v;
            }
            if(fault(start))return 82;
            break;
        reset:;
        }
        return count_letters(seen);
    }
    template<int D> void run(Stats& stat){
        int k[4]={};
        for(int q=0;q<(D==4?1:82);q++){
            for(int start=0;start<n;start++){
                int off=0;
                for(int j=0;j<len[start];j++){
                    if(j && j%D==0)off=(off+q)%82;
                    a[start][j]=82+(raw[start][j]+82-off)%82;
                }
            }
            for(k[3]=0;k[3]<(D==4?82:1);k[3]++)
            for(k[2]=0;k[2]<(D>=3?82:1);k[2]++){
                budget();
                for(k[1]=0;k[1]<(D>=2?82:1);k[1]++){
                    int sizes[82];
                    Mask seen=0;
                    for(int j=0;j<len[0];j++){
                        int x=int(a[0][j])-k[j%D];
                        Mask bit=members[x];
                        if(!(seen&bit)){
                            sizes[x%82]=suffix<D>(j+1,k,bit,seen);
                            seen|=bit;
                        }
                    }
                    int rest=fault(0)?82:count_letters(seen);
                    for(int sp=0;sp<82;sp++){
                        U id=q;
                        for(int r=D-1;r>=0;r--)id=id*82+(k[r]+sp)%82;
                        stat.put(id,(members[sp]&seen)?sizes[sp]:rest);
                    }
                }
            }
        }
    }
    void solve(const Words& ws,int d,Stats& st){
        switch(d){
            case 1:return run<1>(st);
            case 2:return run<2>(st);
            case 3:return run<3>(st);
            case 4:return run<4>(st);
        }
        for(int sp=0;sp<82;sp++)for(size_t wi=0;wi<ws.size();wi++){
            const auto&w=ws[wi];
            int s=0;Mask used=0;bool bad=false;
            for(int i=0;i<n;i++){
                int j=i-s;
                int x=(raw[s][j]+82-w[j%w.size()]%82)%82;
                if(x==sp)s=i+1;
                else if(raw[s][j]>=82){bad=true;break;}
                else used|=members[x];
            }
            st.put(wi*82+sp,bad?82:count_letters(used));
        }
    }
};
int main(int argc,char**argv){return launch<Scan>(argc,argv);}
