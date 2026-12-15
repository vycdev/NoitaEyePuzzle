// Disjoint blocks of at most three phases. A lower bound on free draws.
#define W813_LIBRARY
#include "scan.cpp"
#include <string>

string decimal(U x){
    string out;
    do{
        out=char('0'+int(x%10))+out;
        x/=10;
    }while(x);
    return out;
}

struct Blocks : Solver {
    I trials=0;
    U minimum(int i,int len){
        if(len==1){
            U z=0;
            for(int t=0;t<n;t++)z+=weight[sizeMax(singles[i][t])];
            ++trials;
            return z;
        }
        int j=i+1,k=i+2;
        for(int a=i;a<i+len;a++)for(int b=a+1;b<i+len;b++){
            if(!route)pairForward(a,b);
            else pairReverse(a,b);
        }
        U best=unit*n;
        auto& ij=pairTable[i][j];
        if(len==2){
            for(int d=0;d<n;d++){
                U z=0;
                for(int t=0;t<n;t++)z+=weight[sizeMax(ij[d][t])];
                best=min(best,z);
            }
            trials+=n;
            return best;
        }
        auto& ik=pairTable[i][k];
        auto& jk=pairTable[j][k];
        trials+=n*n;
        if(!route){
            // Two shifts from the first phase. Rotate the last pair
            // once per relative shift to align with the first.
            for(int a=0;a<n;a++)for(int b=0;b<n;b++){
                auto &A=ij[a],&B=ik[b],&C=jk[(n+b-a)%n];
                int x=(n-a)%n;
                U z=0;
                for(int t=0;t<n;t++){
                    z+=weight[sizeMax(A[t]&B[t]&C[x])];
                    if(++x==n)x=0;
                }
                best=min(best,z);
            }
        }else{
            // Successive shifts from right to left. Use the middle
            // phase as origin and split the wrapped gap into two runs.
            for(int b=n-1;b>=0;b--)for(int a=n-1;a>=0;a--){
                auto &bc=jk[b],&ac=ik[(a+b)%n],&ab=ij[a];
                U z=0;
                for(int e=0;e<n-a;e++)z+=weight[sizeMax(bc[e]&ac[e+a]&ab[e+a])];
                for(int e=n-a;e<n;e++)z+=weight[sizeMax(bc[e]&ac[e+a-n]&ab[e+a-n])];
                best=min(best,z);
            }
        }
        return best;
    }
    int errors(U x,int g){
        if(x<=unit*g)return 0;
        U loss=unit-weight[n];
        if(!route)return int((x-unit*g-1)/loss)+1;
        int k=0;
        while(unit*g+loss*k<x)++k;
        return k;
    }
    void runBlock(){
        read();
        assert(samp=='X');
        if(!route)nested();else gaps();
        for(L=lo;L<=hi;L++){
            trials=0;
            int first=0,last=n;
            if(mode==1){
                first=accumulate(w,w+L,0)%n;
                last=first+1;
            }
            for(S=first;S<last;S++){
                checkTime();
                assignPhases();
                for(int i=0;i<L;i++)for(int t=0;t<n;t++)singles[i][t]=intra(block[i][t]);
                cout<<L<<' '<<S;
                for(int i=0;i<L;i+=3){
                    U x=minimum(i,min(3,L-i));
                    cout<<' '<<decimal(x);
                    for(int g:{27,30,37,limit})cout<<' '<<errors(x,g);
                }
                cout<<'\n';
            }
            cout<<"trials "<<trials<<'\n';
        }
        cout<<"end "<<decimal(unit)<<'\n'<<flush;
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
            Blocks x{};
            x.route=stoi(argv[1]);
            x.runBlock();
            cout<<"cpu "<<cpu()-start<<'\n'<<flush;
        }
    }catch(const runtime_error &e){
        cerr<<e.what()<<'\n';return 2;
    }
}
