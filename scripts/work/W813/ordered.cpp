// Larger periods. Recenter dynamically on one shift. The last phase
// fixes the actual absolute rotation exactly once per relative assignment.
#define W813_LIBRARY
#include "scan.cpp"
#include "quick.h"

void printLarge(U x){
    if(x>=10)printLarge(x/10);
    cout<<int(x%10);
}

struct Ordered : Solver {
    using DoubleRow=array<U,2*N>;
    vector<DoubleRow> dup[K][K];
    vector<array<uint16_t,2*N>> shortPair[3];
    int built,anchor[K];
    U powers[K+1],rejected[K+1];
    I anchorTotal=0,passedHash=0;
    void build(int depth){
        int j=order[depth];
        if(depth<=built)return;
        for(int r=0;r<depth;r++){
            int i=order[r];
            // Forward coordinates relative to the old phase. Reverse
            // coordinates relative to the incoming phase.
            int a=route?j:i,b=route?i:j;
            auto &v=pairTable[a][b];
            v.resize(n);
            if(!route)pairForward(a,b);
            else pairReverse(a,b);
            auto &to=dup[depth][r];
            to.resize(n);
            if(depth==3)shortPair[r].resize(n);
            for(int d=0;d<n;d++)for(int x=0;x<n;x++){
                if(depth==3)shortPair[r][d][x]=shortPair[r][d][x+n]=packSizes(v[d][x]);
                to[d][x]=to[d][x+n]=v[d][x];
            }
        }
        built=depth;
    }
    void finish(){
        int rot=(S+n-h[L-1])%n;
        Row original;
        for(int e=0;e<n;e++)original[(e+rot)%n]=stackMask[L][e];
        for(int i=0;i<L;i++)h[i]=(h[i]+rot)%n;
        if(mode==1){
            int x=0;
            for(int i=0;i<L;i++){
                x=(x+w[i])%n;
                assert(x==h[i]);
            }
            for(int e=0;e<n;e++){
                int m=count(book,book+n,book[e]);
                assert(original[e]&bit(m-1));
                for(int i=0;i<L;i++)for(auto a:block[i][(e+n-h[i])%n]){
                    int q=0;
                    for(int t=1;t<=p[a].y;t++)q+=book[(e+n+(route?t:-t))%n]==book[e];
                    assert(q>=p[a].q[m-1] && q<=p[a].upper[m-1]);
                }
            }
            stat.leaf++;
        }else if(mode==3){
            cout<<"word";
            for(int i=0;i<L;i++)cout<<' '<<(h[i]+n-(i?h[i-1]:0))%n;
            cout<<'\n';
            stat.leaf++;
        }else leaf(original);
        for(int i=0;i<L;i++)h[i]=(h[i]+n-rot)%n;
    }
    void join(int depth){
        tick();
        if(depth==L){finish();return;}
        build(depth);
        int j=order[depth];
        auto &src=stackMask[depth],&dst=stackMask[depth+1];
        uint16_t shortSrc[N];
        if(depth==3)for(int e=0;e<n;e++)shortSrc[e]=packSizes(src[e]);
        for(int ix=0;ix<n;ix++){
            int z=route?n-1-ix:ix;
            if(mode==1 && z!=anchor[j])continue;
            h[j]=z;
            const U *parts[K];
            const uint16_t *small[3];
            for(int r=0;r<depth;r++){
                int y=h[order[r]];
                int d=route?y-z:z-y;
                if(d<0)d+=n;
                if(depth==3)small[r]=shortPair[r][d].data()+n-(route?z:y);
                parts[r]=dup[depth][r][d].data()+n-(route?z:y);
            }
            stat.tries[depth+1]++;
            int rough=0;
#ifndef FULL_MASKS
            rough=depth==3 ? quickSum(shortSrc,small,n) : 0;
            if(rough>240*limit && mode==0 && L>=11){
                rejected[depth+1]+=powers[L-depth-1];
                continue;
            }
#endif
            if(depth==1)copy_n(parts[0],n,dst.begin());
            else if(depth==2){
                for(int e=0;e<n;e++)dst[e]=src[e]&parts[0][e]&parts[1][e];
            }else if(depth==3){
                for(int e=0;e<n;e++)dst[e]=src[e]&parts[0][e]&parts[1][e]&parts[2][e];
            }else{
                for(int e=0;e<n;e++){
                    U z=src[e];
                    for(int r=0;r<depth;r++)z&=parts[r][e];
                    dst[e]=z;
                }
            }
            if(mode && depth==3){
                U exact=0;
                for(int e=0;e<n;e++)exact+=weight[sizeMax(dst[e])];
                // Compare without multiplying the large numerator by 240.
                assert(exact/unit>U(rough/240) || (exact/unit==U(rough/240)
                    && (exact%unit)*240>=unit*(rough%240)));
            }
            if(bound(dst)){
                stat.kept[depth+1]++;
                // A canonical, order-independent check of surviving shifts.
                I hash=S*101+depth;
                for(int r=0;r<depth;r++){
                    int u=order[r],v=order[r+1];
                    if(r==0 && route)swap(u,v);
                    if(r==1 && route)u=order[0];
                    hash=hash*83+(n+h[u]-h[v])%n+1;
                }
                passedHash+=hash*hash*hash;
                join(depth+1);
            }else rejected[depth+1]+=powers[L-depth-1];
        }
    }
    void atSum(){
        assignPhases();
        U scores[K]{};
        for(int i=0;i<L;i++){
            order[i]=i;
            for(int e=0;e<n;e++){
                singles[i][e]=intra(block[i][e]);
                scores[i]+=weight[sizeMax(singles[i][e])];
            }
        }
        stable_sort(order,order+L,[&](int a,int b){return scores[a]>scores[b];});
        if(route && L>1)swap(order[0],order[1]);
        built=0;
        int i=order[0];
        anchorTotal+=i!=L-1;
        h[i]=0;
        if(mode==1){
            int sum=0;
            for(int r=0;r<L;r++)anchor[r]=sum=(sum+w[r])%n;
            int base=anchor[i];
            for(int r=0;r<L;r++)anchor[r]=(n+anchor[r]-base)%n;
        }
        // At depth 1 check all phases, so this initial cut is
        // independent of which one was picked as origin.
        stat.tries[1]++;
        if(*max_element(scores,scores+L)>unit*limit){
            rejected[1]+=powers[L-1];return;
        }
        stat.kept[1]++;
        stackMask[1]=singles[i];
        join(1);
    }
    void runOrdered(){
        read();
        if(route)gaps();else nested();
        powers[0]=1;
        for(int i=1;i<=hi;i++)powers[i]=powers[i-1]*n;
        for(L=lo;L<=hi;L++){
            stat=Stats{};
            fill(rejected,rejected+K+1,0);
            anchorTotal=passedHash=0;
            if(mode==2)tiny.assign(power[L],0);
            if(mode==1){
                S=accumulate(w,w+L,0)%n;
                atSum();assert(stat.leaf==1);
            }else{
                for(S=0;S<n;S++){
                    checkTime();
                    atSum();
                }
                U count=stat.leaf;
                for(int j=1;j<=L;j++)count+=rejected[j];
                assert(count==powers[L]);
            }
            cout<<L<<' '<<anchorTotal<<' '<<stat.leaf<<' '<<stat.fit<<' '<<passedHash;
            for(auto v:{stat.tries,stat.kept})for(int j=1;j<=L;j++)cout<<' '<<v[j];
            for(int j=1;j<=L;j++){cout<<' ';printLarge(rejected[j]);}
            cout<<'\n';
            if(mode==2){
                for(auto x:tiny)cout<<x<<' ';
                cout<<'\n';
            }
        }
        cout<<"end "<<nodes<<'\n';
    }
};

int main(int argc,char **argv){
    assert(argc==3);
    deadline=stod(argv[2]);
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    try{
        while(cin>>ws && !cin.eof()){
            double start=cpu();
            Ordered x{};
            x.route=stoi(argv[1]);
            x.runOrdered();
            cout<<"cpu "<<cpu()-start<<'\n'<<flush;
        }
    }catch(const runtime_error &e){
        cerr<<e.what()<<'\n';return 2;
    }
}
