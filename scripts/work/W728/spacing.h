// Fast symbol bounds via trit masks. Low-first equals digit reversal
// followed by a fixed relabelling of all 27 possible symbols.
struct Space {
    using U=unsigned;
    U lut[4][82][82]{},reverse[82]{};
    int N[9]{},Y[9][192]{},total=0;
    struct Extrema {
        int high=0, gap=10000;
        u64 both=0;
    } rec[2][2][2];
    u64 calls[2][2]{};
    void prepare(){
        for(U x=0;x<81;x++){
            reverse[x]=(x/27)+3*((x/9)%3)+9*((x/3)%3)+27*(x%3);
            for(U y=0;y<81;y++){
                U z[]={x/3,9*(x%3)+y/9,3*(x%9)+y/27,x%27};
                for(int h=0;h<4;h++)for(U i:{x,81u})for(U j:{y,81u})
                    lut[h][i][j]|=1u<<z[h];
            }
        }
        reverse[81]=81;
    }
    template<bool wild> bool scan(Extrema* rec,const U *tab,bool* pass) {
        int f[27]{},g[27]{};
        U twice=0;
        for(int p=0;p<9;p++){
            int seen[27]{};
            U forced=0;
            auto emit=[&](U m,int pos){
                U certain=(m&(m-1))?0:m;
                twice|=forced&certain;
                forced=certain;
                do{
                    int rank=__builtin_ctz(m);
                    f[rank]++;
                    g[rank]=max(g[rank],pos-seen[rank]);
                    seen[rank]=pos+1;
                    m&=m-1;
                }while(wild && m);
            };
            for(int j=0,k=0;j<N[p];j+=3,k+=4) {
                int x=tab[Y[p][j]],y=tab[Y[p][j+1]],z=tab[Y[p][j+2]];
                emit(lut[0][x][0],k);
                if(j+1<N[p])emit(lut[1][x][y],k+1);
                if(j+2<N[p]){
                    emit(lut[2][y][z],k+2);
                    emit(lut[3][z][0],k+3);
                }
            }
            for(int h=0;h<27;h++)g[h]=max(g[h],4*N[p]/3-seen[h]);
        }
        bool possible=false;
        for(int h=0;h<27;h++){
            bool joint=f[h]*10>=total && g[h]<=40;
            for(int mode=0;mode<2;mode++) {
                if(mode && (twice>>h&1))continue;
                if(wild){
                    possible|=joint || f[h]>rec[mode].high || g[h]<rec[mode].gap;
                }else{
                    rec[mode].high=max(rec[mode].high,f[h]);
                    rec[mode].gap=min(rec[mode].gap,g[h]);
                    pass[mode]|=joint;
                }
            }
        }
        return possible;
    }
    __attribute__((noinline)) void visit(int dir,int side,const Deck &code,int extra){
        U tab[82];
        int spare=-1;
        for(int j=0;j<82;j++){
            tab[j]=side?reverse[code[j]]:code[j];
            if(tab[j]==81)spare=j;
        }
        bool pass[2]={};
        calls[dir][side]++;
        auto *r=rec[dir][side];
        if(!scan<true>(r,tab,pass))return;
        int step=extra==2?9:extra?3:1;
        for(int z=0;z<81;z+=step){
            tab[spare]=z;
            scan<false>(r,tab,pass);
        }
        for(int j=0;j<2;j++)r[j].both+=pass[j];
    }
    void report(){
        for(int i=0;i<2;i++)for(int j=0;j<2;j++){
            cout<<calls[i][j];
            for(auto &r:rec[i][j])cout<<" "<<r.high<<" "<<r.gap<<" "<<r.both;
            cout<<"\n";
        }
    }
};
