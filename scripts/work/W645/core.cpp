#define FAULT_LIB
#include "faults.cpp"
#include <set>

int strength(const Row &y){
    set<int> seen;
    int score=0;
    for(int j=0;j<(int)y.size();++j)
        if(!seen.insert(y[j]).second) score+=max(0,40-j);
    return score;
}

struct Find{
    int length=0,offset=0;
    long long visits=0,calls=0;
    bool test(Row y,bool replay){
        auto rev=y;
        reverse(rev.begin(),rev.end());
        int back=strength(rev)>strength(y);
        ++calls;
        bool ok;
        if(!replay){
            Decision d;
            ok=d.exists(y,back);
            visits+=d.nodes;
        }else{
            // The input reverses along with the pattern, preserving every
            // cut. Use zero-budget exact multiplicity increments.
            if(back) swap(sides[0],sides[1]);
            Forward other;
            ok=other.exists(back?rev:y,0);
            visits+=other.nodes;
            if(back) swap(sides[0],sides[1]);
        }
        if(visits>30000000000LL) throw overflow_error("cap");
        return ok;
    }
    void grow(const Row &y){
        for(int i=0;i+length<(int)y.size();++i){
            while(i+length<(int)y.size() && test(Row(y.begin()+i,y.begin()+i+length+1),false)){
                ++length;
                offset=i;
            }
        }
    }
    void verify(const Row &y,int h,int i){
        assert(test(Row(y.begin()+i,y.begin()+i+h),true));
        for(int p=0;p+h<(int)y.size();++p)
            assert(!test(Row(y.begin()+p,y.begin()+p+h+1),true));
        length=h;
        offset=i;
    }
};

int brute_core(Row y){
    const Tape &t=sides[0][0];
    int n=t.text.size(),m=y.size(),best=0;
    for(int mask=0;mask<1<<(n-1);++mask){
        vector<string> tokens;
        int last=0;
        for(int k=0;k<n;++k) if((mask>>k&1) || t.end[k]==k+1){
            tokens.push_back(t.text.substr(last,k+1-last));
            last=k+1;
        }
        for(int i=0;i<m;++i) for(int s=0;s<(int)tokens.size();++s){
            for(int j=0;i+j<m && s+j<(int)tokens.size();++j){
                bool ok=true;
                for(int h=0;h<j;++h)
                    if(y[i+h]==y[i+j] && tokens[s+h]!=tokens[s+j]) ok=false;
                if(!ok) break;
                best=max(best,j+1);
            }
        }
    }
    return best;
}
int main(int argc,char **){
    int a,b,z=0;
    while(cin>>a>>b && a>=0){
        input();
        if(z++>=96) continue;
        auto y=eyes[0];
        Find f,g;
        f.grow(y);
        assert(f.length==brute_core(y));
        g.verify(y,f.length,f.offset);
    }
    input();
    int idx=0;
    for(auto y:eyes){
        auto begin=chrono::steady_clock::now();
        Find f;
        try{
            if(argc==1) f.grow(y);
            else{
                cin>>a>>b;
                assert(cin);
                if(a>0) f.verify(y,a,b);
                else f.length=-1;
            }
        }catch(overflow_error&){f.length=-1;}
        cout<<idx++<<" "<<f.length<<" "<<f.offset<<" "<<f.calls<<" "<<f.visits<<" "
            <<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<endl;
    }
}
