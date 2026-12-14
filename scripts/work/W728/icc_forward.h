// Anonymous index of coincidence. All letters touching code 81 are free.
struct Space{
    int N[9]{},Y[9][192]{},total=0;
    int tab[2][82]{};
    u64 calls[2][2]{};
    int bound[2][2]{};
    void prepare(){
        for(int i=0;i<82;i++){
            int n=i;
            tab[0][i]=i;
            for(int j=0;j<4;j++) {tab[1][i]=tab[1][i]*3+n%3;n/=3;}
        }
        tab[1][81]=81;
    }
    __attribute__((noinline)) void visit(int d,int side,const Deck &code,int){
        int lut[82];
        for(int i=0;i<82;i++)lut[i]=tab[side][code[i]];
        int h[27]{};
        for(int i=0;i<9;i++){
            for(int j=0;j<N[i];j+=3){
                int a=lut[Y[i][j]],b=lut[Y[i][j+1]],c=lut[Y[i][j+2]];
                if(a!=81)h[a/3]++;
                if(j+1<N[i] && a!=81 && b!=81)h[(a%3)*9+b/9]++;
                if(j+2<N[i] && c!=81){
                    if(b!=81)h[(b%9)*3+c/27]++;
                    h[c%27]++;
                }
            }
        }
        int rest=total, mx=0,score=0;
        for(int z:h){rest-=z;mx=max(mx,z);score+=z*(z-1);}
        score+=rest*(rest-1+2*mx);
        bound[d][side]=max(bound[d][side],score);
        calls[d][side]++;
    }
    void report(){
        for(int i=0;i<2;i++)for(int j=0;j<2;j++)
            cout<<calls[i][j]<<" "<<bound[i][j]<<"\n";
    }
};
