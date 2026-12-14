#include "phase.hpp"

struct Study {
    const Record& rec;
    Phase phase;
    Wire coord[2][2][9];
    map<tuple<int,int,int>,Totals> cache;
    Study(const Record& input,int dr):rec(input),phase(input,dr){
        for(int f:{1,3}) for(int h:{0,1}) for(int m=0;m<9;m++){
            auto a=coordinates(rec,rec.lines[m],f,h,false);
            assert(a==coordinates(rec,rec.lines[m],f,h,true));
            coord[f/2][h][m]=a;
        }
    }
    // Return a positive partial count only for early-exit existence queries.
    Totals sweep(int f,int h,int width,bool all,bool replay){
        auto key=make_tuple(f,h,width);
        if(!replay && cache.count(key)) return cache.at(key);
        Totals stats;
        for(int lo=1;lo<=82;lo++){
            auto block=phase.membership(lo,width);
            Mask common(words,ones);
            common.back()=endmask;
            array<Mask,9> masks;
            Replay independent(rec,phase.dir,lo,width);
            bool live=true;
            for(int m=0;m<9;m++){
                const auto& w=coord[f/2][h][m];
                masks[m]=feasible(block,w);
                if(replay) independent.check(w,masks[m]);
                Word any=0;
                for(int j=0;j<words;j++){
                    common[j]&=masks[m][j];
                    any|=common[j];
                }
                if(!any){
                    live=false;
                    if(!all) break;
                }
            }
            if(live){
                stats.blocks++;
                for(auto x:common) stats.common+=__builtin_popcountll(x);
                stats.best=9;
                if(!all) return stats;
            }else if(all && stats.best<9){
                for(int j=0;j<words;j++){
                    Word ge[10]={ones};
                    for(int i=0;i<9;i++) for(int q=i+1;q>=1;q--)
                        ge[q]|=ge[q-1]&masks[i][j];
                    while(stats.best<9 && ge[stats.best+1]) ++stats.best;
                }
            }
        }
        if(all){
            if(cache.count(key)){
                Totals prev=cache.at(key);
                assert(prev.common==stats.common && prev.best==stats.best && prev.blocks==stats.blocks);
            }
            cache[key]=stats;
            cout<<"sweep "<<phase.dir<<' '<<f<<' '<<h<<' '<<width<<' '<<stats.blocks<<' '<<stats.common
                <<' '<<stats.best<<' '<<replay<<endl;
        }
        return stats;
    }
};
int main(int argc,char** argv){
    auto start=chrono::steady_clock::now();
    assert(argc==2);
    Record rec;
    int dr=stoi(argv[1]);
    Study s(rec,dr);
    int ncase;
    cin>>ncase;
    for(int i=0;i<ncase;i++){
        int lo,width,f,h,n,q;
        cin>>lo>>width>>f>>h>>n>>q;
        Wire w(n);
        for(int& c:w) cin>>c;
        auto seq=coordinates(rec,w,f,h,false);
        auto b=s.phase.membership(lo,width);
        auto m=feasible(b,seq);
        Replay(rec,dr,lo,width).check(seq,m);
        assert((m[q/64]>>(q%64))&1);
    }
    cout<<"controls "<<ncase<<endl;
    for(int f:{1,3}) for(int h:{0,1}){
        int l=0,r=82;
        for(int a:{27,30,37}){
            auto count=s.sweep(f,h,a,true,false);
            if(count.common) r=min(r,a);
            else l=max(l,a);
        }
        while(l+1<r){
            int a=(l+r)/2;
            if(s.sweep(f,h,a,false,false).common) r=a;
            else l=a;
        }
        assert(!s.sweep(f,h,l,true,true).common);
        assert(s.sweep(f,h,r,true,true).common);
        cout<<"minimum "<<dr<<' '<<f<<' '<<h<<' '<<r<<endl;
    }
    cout<<"elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
