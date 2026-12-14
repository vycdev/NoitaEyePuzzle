// Precompute forced reset positions by phase. Each pre-hit set rotates by -b[r].
#include "long.hpp"
struct Sets{
    static constexpr Mask FULL=(Mask(1)<<82)-1;
    struct Row{
        int a[200],end;
        bool fault;
        unsigned char cut[4][82];
        Mask prefix[201][4];
    } rows[200];
    int n;
    void init(const Packet&t,const Panel&p){
        assert(t.m==82);
        n=p.n;
        for(int i=0;i<n;++i){
            Row&r=rows[i];
            int s=t.stop;
            r.fault=false;r.end=n-i;
            for(int j=0;j<r.end;++j){
                int u=U(16807)*s%P;
                int a=(p.y[i+j]+82-(81ULL*u+P/2)/P)%82;
                r.a[j]=a;
                s=(t.mul?U(u)*p.z[i+j]:U(u)+p.z[i+j])%P;
                if(j<=32)assert(p.table[i][j]==(s?a:~a));
                if(!s){ r.end=j+1;r.fault=true; }
            }
        }
    }
    template<int D> void run(Stats& stat){
        U id=0;
        for(int q=0;q<(D==4?1:82);q++){
            for(int i=0;i<n;i++){
                Row &r=rows[i];
                for(int h=0;h<D;h++){
                    fill_n(r.cut[h],82,r.end);
                    r.prefix[0][h]=0;
                }
                for(int j=0;j<r.end;j++){
                    int a=(r.a[j]+82-(q*(j/D))%82)%82;
                    auto &v=r.cut[j%D][a];
                    if(v==r.end)v=j;
                    copy_n(r.prefix[j],D,r.prefix[j+1]);
                    r.prefix[j+1][j%D]|=Mask(1)<<a;
                }
            }
            int b[4]={};
            for(b[3]=0;b[3]<(D>3?82:1);b[3]++)
            for(b[2]=0;b[2]<(D>2?82:1);b[2]++)
            for(b[1]=0;b[1]<(D>1?82:1);b[1]++){
                if(!(id%6724))budget();
                for(b[0]=0;b[0]<82;b[0]++){
                    Mask support=0;
                    bool failed=false;
                    for(int i=0;i<n;){
                        auto&r=rows[i];
                        int cut=r.end;
                        for(int h=0;h<D;h++)cut=min(cut,int(r.cut[h][b[h]]));
                        if(cut==r.end&&r.fault){failed=true;break;}
                        for(int h=0;h<D;h++){
                            Mask v=r.prefix[cut][h];
                            support|=(v>>b[h])|(v<<(82-b[h]));
                        }
                        i+=cut+1;
                    }
                    stat.put(id++,failed?82:count_letters(support&FULL));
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
        U id=0;
        for(const auto& w:ws)for(int sp=0;sp<82;sp++){
            Mask mask=0;bool failed=false;int start=0;
            for(int i=0;i<n;i++){
                int j=i-start;
                auto&r=rows[start];
                int x=(r.a[j]+164-sp-w[j%w.size()]%82)%82;
                if(x==0)start=i+1;
                else if(r.fault&&j==r.end-1){failed=true;break;}
                else mask|=Mask(1)<<x;
            }
            st.put(id++,failed?82:count_letters(mask));
        }
    }
};
int main(int argc,char**argv){return launch<Sets>(argc,argv);}
