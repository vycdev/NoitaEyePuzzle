// W776 control C1: random two-chain instances on the real tape against brute force.
// Each chain has 4 levels (level 0 at the common time u, copy levels 1..3).
// good = real bank membership AND a random subtree mask, off/cont random masks.
// Brute force enumerates every count path (0..82 per step) and its reader triple.
#define main w700_main_unused
#include "history.cpp"
#undef main
#include "core776.hpp"
#include <random>
#include <set>
static Record* R;
static vector<unsigned char> slots(int dir,int x,long W0,int n){
    // per-tick simulation of one coordinate from time 0 (independent of both cores)
    int s=x; vector<unsigned char> out(n);
    for(long t=0;t<W0+n;t++){
        if(t>=W0) out[t-W0]=s;
        int k=dir==1?t%82:81-t%82, a=82-k, b=R->j[k];
        if(b){ if(s==a) s=b; else if(s==b) s=a; }
    }
    return out;
}
int main(int argc,char** argv){
    Record rec; R=&rec;
    int N=argc>1?stoi(argv[1]):400;
    mt19937_64 g(776);
    const int n=420,U0=12,m=4;
    long feas=0,infeas=0,bad1=0,bad2=0,inst=0;
    for(int it=0;it<N;it++){
        int dir=g()%2?1:-1, lo=1+g()%82, step=1+g()%40;
        array<char,83> bank{}; for(int i=0;i<37;i++) bank[1+(lo-1+i*step)%82]=1;
        long W0=g()%(4484L*82);
        double dg=0.6+0.4*(g()%1000)/1000.0, doff=0.4+0.6*(g()%1000)/1000.0, dc=0.2+0.8*(g()%1000)/1000.0;
        uniform_real_distribution<double> U(0,1);
        Chain C[2];
        vector<vector<unsigned char>> full[2];
        bool plant=it%2; // half the instances: chain 1 requests chain 0's coordinates (feasible cases occur)
        int xs[2][4];
        for(int p=0;p<2;p++) for(int j=0;j<m;j++) xs[p][j]=(p&&plant&&j>0&&g()%4)?xs[0][j]:1+g()%82;
        for(int p=0;p<2;p++){
            C[p].m=m;
            for(int j=0;j<m;j++){
                int x=xs[p][j];
                auto sl=slots(dir,x,W0,n);
                full[p].push_back(sl);
                LB gd((n+63)/64,0);
                for(int i=0;i<n;i++) if(bank[sl[i]] && U(g)<dg) lset(gd,i);
                C[p].good.push_back(gd);
                LB o((n+63)/64,0); for(int i=0;i<n;i++) if(U(g)<(j<m-1?doff:dc)) lset(o,i);
                if(j<m-1) C[p].off.push_back(o); else C[p].cont=o;
            }
            for(int q=0;q<3;q++) C[p].slot[q]=full[p][1+q];
        }
        LB u1=coupledU(C[0],C[1],n,bank), u2=coupled2D(C[0],C[1],n,bank);
        for(int u=0;u<U0;u++){
            set<int> tr[2];
            for(int p=0;p<2;p++){
                auto& c=C[p];
                if(!lget(c.good[0],u)) continue;
                for(int t1=u;t1<=u+82 && t1<n;t1++){
                    if(!lget(c.off[0],t1)||!lget(c.good[1],t1)) continue;
                    for(int t2=t1;t2<=t1+82 && t2<n;t2++){
                        if(!lget(c.off[1],t2)||!lget(c.good[2],t2)) continue;
                        for(int t3=t2;t3<=t2+82 && t3<n;t3++){
                            if(!lget(c.off[2],t3)||!lget(c.good[3],t3)) continue;
                            bool cont=false; for(int t4=t3;t4<=t3+82 && t4<n;t4++) if(lget(c.cont,t4)){cont=true;break;}
                            if(!cont) continue;
                            tr[p].insert((full[p][1][t1]*83+full[p][2][t2])*83+full[p][3][t3]);
                        }
                    }
                }
            }
            bool f=false; for(int k:tr[0]) if(tr[1].count(k)){f=true;break;}
            (f?feas:infeas)++; inst++;
            if(lget(u1,u)!=f) bad1++;
            if(lget(u2,u)!=f) bad2++;
        }
    }
    cout<<"tiny instances "<<inst<<" feasible "<<feas<<" infeasible "<<infeas<<" primary_mismatch "<<bad1<<" checker_mismatch "<<bad2<<endl;
    return (bad1||bad2)?1:0;
}
