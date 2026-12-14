// Exhaustive forward-language membership, completely independent of the
// inverse engine except for calling it to compare final yes/no bits.
#define W708_SCAN_LIBRARY
#include "scan.cpp"
using Tiny=array<int,5>;
struct Forward {
    int n,d,h;
    bool opt;
    Tiny initial{0,1,2,3,4},pull=initial;
    vector<int> sites;
    vector<int> image[2];
    ll paths=0;
    Tiny after(Tiny x,bool fire){
        rotate(x.begin(),x.begin()+d,x.begin()+n);
        if(!fire) return x;
        Tiny z{};
        for(int i=0;i<n;i++) z[i]=x[pull[i]];
        return z;
    }
    bool legal(){
        for(int r:sites) for(int b:{0,1}){
            if(b && r!=h) continue;
            if(!b && r==h && !opt) continue;
            Tiny z=after(initial,b);
            for(int s:sites) if(z[s]==initial[r]) return false;
        }
        return true;
    }
    void emit(int i,int word,Tiny z,int sizebit,bool safe){
        if(i==5){
            image[0][word]|=sizebit;
            if(safe) image[1][word]|=sizebit;
            paths++;
            return;
        }
        if(i==2) z=initial;
        for(int r:sites){
            int next=word*n+z[r];
            if(r!=h || opt) emit(i+1,next,after(z,false),sizebit,safe);
            if(r==h) emit(i+1,next,after(z,true),sizebit,safe);
        }
    }
    void enumerate(int size){
        for(auto &v:image) v.assign(size,0);
        for(int bank=1;bank<(1<<n);bank++){
            if(!(bank>>h&1)) continue;
            sites.clear();
            for(int r=0;r<n;r++) if(bank>>r&1) sites.push_back(r);
            if(sites.size()>3) continue;
            emit(0,0,initial,1<<(sites.size()-1),legal());
        }
    }
};
int main(){
    cout<<"[\n";
    for(int n:{3,5}){
        auto start=chrono::steady_clock::now();
        Forward f; f.n=n;
        Packet p; p.n=n;p.m=2;p.y={{0,0},{0,0,0}};
        iota(p.reset.begin(),p.reset.end(),0);
        int size=n*n*n*n*n;
        ll decisions[2]={},yes[2]={},pairs=0,forks=0;
        for(f.d=1;f.d<n;f.d++) for(f.h=0;f.h<n;f.h++) for(bool opt:{false,true}){
            f.opt=opt;
            do{
                f.enumerate(size);
                Deck dest{};
                for(int i=0;i<n;i++) dest[f.pull[i]]=i;
                for(int w=0;w<size;w++){
                    int code=w;
                    for(int i=4;i>=0;i--){
                        if(i<2) p.y[0][i]=code%n;
                        else p.y[1][i-2]=code%n;
                        code/=n;
                    }
                    ++pairs;
                    for(int safe=0;safe<=1;safe++){
                        Budget b;
                        Search q(p,f.d,f.h,opt,{1,2,3},b,safe);
                        Result r=q.solve(dest);
                        assert(r.live==f.image[safe][w]);
                        for(int k=0;k<3;k++){
                            assert(r.code[k]!=CAP);
                            decisions[safe]++;
                            yes[safe]+=r.code[k]==OK;
                        }
                        forks+=b.count;
                    }
                }
            }while(next_permutation(f.pull.begin(),f.pull.begin()+n));
        }
        double t=chrono::duration<double>(chrono::steady_clock::now()-start).count();
        assert(decisions[0]==decisions[1]);
        if(n==5) cout<<",\n";
        cout<<"{\"n\":"<<n<<",\"packets\":"<<pairs<<",\"forward_paths\":"<<f.paths
            <<",\"decisions_each\":"<<decisions[0]<<",\"safe_yes\":"<<yes[1]
            <<",\"width_yes\":"<<yes[0]<<",\"forks\":"<<forks<<",\"seconds\":"<<t<<"}";
    }
    cout<<"\n]\n";
}
