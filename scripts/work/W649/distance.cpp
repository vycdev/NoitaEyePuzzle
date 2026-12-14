// Anonymous same-label disagreement. No rank assignment is made or saved.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Byte=uint8_t;
using Text=vector<Byte>;
using Table=array<array<int,83>,10>;
using Group=vector<int>;
using Groups=vector<Group>;
int number(){
    int v;
    cin>>v;
    assert(cin);
    return v;
}
Text line(){
    Text s(number());
    for(Byte &x:s) x=number();
    return s;
}
Groups groups(const Text& s){
    Groups parts(83),out;
    for(int i=0;i<int(s.size());i++) parts[s[i]].push_back(i);
    for(auto &g:parts) if(g.size()>1) out.push_back(g);
    return out;
}

template <int K>
void add(const Group& pos,const Text& a,const Text& b,Text& main,Text& audit,Text& paired){
    const int n=main.size();
    assert(pos.size()==K);
    // Fixed, small group sizes allow independent starts to be vectorized.
    for(int u=0;u<n;u++){
        Byte v[K];
        for(int i=0;i<K;i++) v[i]=a[u+pos[i]];
        Byte best=1;
        for(int i=0;i<K-1;i++){
            Byte score=1;
            for(int j=i+1;j<K;j++) score+=Byte(v[i]==v[j]);
            best=max(best,score);
        }
        main[u]+=K-best;
    }
    for(int u=0;u<n;u++){
        Byte v[K];
        for(int i=0;i<K;i++) v[i]=b[u+pos[K-1-i]];
        Byte misses=0;
        for(int i=1;i<K;i+=2) misses+=Byte(v[i-1]!=v[i]);
        paired[u]+=misses;
        for(int i=1;i<K;i++){
            for(int j=i;j>0;j--){
                Byte lo=min(v[j-1],v[j]),hi=max(v[j-1],v[j]);
                v[j-1]=lo;
                v[j]=hi;
            }
        }
        Byte best=1,run=1;
        for(int i=1;i<K;i++){
            run=(v[i]==v[i-1])?run+1:1;
            best=max(best,run);
        }
        audit[u]+=K-best;
    }
}

struct Summary {
    int length=0,all=1000,printed=1000;
    int64_t total=0,restricted=0;
    Groups g;
    explicit Summary(const Text& eyes):length(eyes.size()),g(groups(eyes)){}
    void scan(const Text& a,const Text& b,int phase,bool literal){
        int n=int(a.size())-length+1;
        assert(n>0 && a.size()==b.size() && length<256);
        Text count(n),check(n),lower(n);
        for(auto &p:g){
            switch(p.size()){
                case 2:add<2>(p,a,b,count,check,lower);break;
                case 3:add<3>(p,a,b,count,check,lower);break;
                case 4:add<4>(p,a,b,count,check,lower);break;
                case 5:add<5>(p,a,b,count,check,lower);break;
                case 6:add<6>(p,a,b,count,check,lower);break;
                default:assert(false);
            }
        }
        int best=*min_element(count.begin(),count.end());
        int other=1000;
        for(int u=0;u<n;u++){
            if(lower[u]<=best) other=min(other,int(check[u]));
            assert(lower[u]<=check[u] && check[u]==count[u]);
        }
        assert(best==other);
        total+=n;
        all=min(all,best);
        if(literal) for(int u=(10-phase)%10;u<n;u+=10){
            printed=min(printed,int(count[u]));
            restricted++;
        }
    }
};

int main(){
    ios_base::sync_with_stdio(false);
    int nt=number();
    while(nt--){
        Summary test(line());
        Text a=line(),b=line();
        test.scan(a,b,0,true);
        assert(test.all==number());
    }
    vector<Summary> eyes;
    for(int i=0;i<9;i++) eyes.emplace_back(line());
    vector<Text> poems(50);
    for(auto &p:poems) p=line();
    for(int key=0;key<24;key++){
        bool literal=number();
        Table maps,sw;
        for(auto &row:maps) for(int &v:row) v=number();
        int drift=number(),cumulative=number();
        array<int,10> adds;
        for(int &a:adds) a=number();
        for(auto &row:sw) for(int &v:row) v=number();
        for(int phase=0;phase<10;phase++){
            for(auto &p:poems){
                Text a(p.size()),b(p.size());
                int total=0;
                int constant=cumulative && phase?maps[phase-1][0]:0;
                for(int i=0;i<int(p.size());i++){
                    int j=(phase+i)%10;
                    a[i]=(maps[j][p[i]]+drift*((phase+i)/10))%83;
                    total=adds[j]+(cumulative?total:0);
                    b[i]=(sw[j][p[i]]+total)%83;
                    assert(a[i]==(b[i]+constant)%83);
                }
                for(auto &s:eyes) s.scan(a,b,phase,literal);
            }
        }
        cerr<<"completed declaration "<<key+1<<endl;
    }
    for(auto &s:eyes) cout<<s.total<<" "<<s.restricted<<" "<<s.all<<" "<<s.printed<<endl;
}
