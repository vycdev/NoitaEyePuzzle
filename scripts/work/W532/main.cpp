#include "common.hpp"
Data d;
using Ids=vector<int>;
Ids same[9][136][136],all;
// Streaming direct comparison. The state history is chronological, so
// return the lexicographically first (later,earlier) contradiction.
Pair stream(const B* x,const B* y,int n,const Book& k,char t,int m){
    B hist[9][136];
    int count[9]={},q=0;
    for(int j=0;j<n;++j){
        for(int h=0;h<count[q];++h){
            int i=hist[q][h];
            if((x[i]==x[j])!=(y[i]==y[j])) return {j,i};
        }
        hist[q][count[q]++]=j;
        if(k.step(x[j],t)&&++q==m)q=0;
    }
    return {n,255};
}
// Independent prefix counts may start at any phase.
// Canonical code at a position is the first local index of its type.
Pair canonical(const B* x,const B* y,int n,const int* pref,int m){
    B l[9][40],r[9][83];
    int low=pref[0];
    for(int j=0;j<n;++j){
        int q=pref[j]%m;
        if(j==0 || (pref[j]!=pref[j-1] && pref[j]<low+m)){
            fill_n(l[q],40,255);
            fill_n(r[q],83,255);
        }
        auto& a=l[q][x[j]];
        auto& b=r[q][y[j]];
        if(a==255)a=j;
        if(b==255)b=j;
        if(a!=b)return {j,min(a,b)};
    }
    return {n,255};
}
// Any complete match must include this pair. Scan in opposite directions,
// using a different state representation for the two null replays.
Pair forward(const B* x,int n,const Book& k,char t,int m){
    B pos[9][40];
    uint64_t bits[9]={};
    int q=0;
    for(int i=0;i<n;++i){
        auto mask=1ULL<<x[i];
        if(bits[q]&mask)return {i,pos[q][x[i]]};
        bits[q]|=mask;
        pos[q][x[i]]=i;
        if(k.step(x[i],t)&&++q==m)q=0;
    }
    return {-1,-1};
}
Pair backward(const B* x,int n,const int* pref,int m){
    int seen[9][40];
    uint64_t mask[9]={};
    for(int i=n-1;i>=0;--i){
        int q=pref[i]%m;
        if(mask[q]>>x[i]&1)return {seen[q][x[i]],i};
        mask[q]|=1ULL<<x[i];
        seen[q][x[i]]=i;
    }
    return {-1,-1};
}
const Ids& possible(int b,Pair tie){
    return tie.first==-1?all:same[b][tie.first][tie.second];
}
void plants(){
    ifstream f(dir+"plants");
    string lang;
    char t;
    int m,n,j,i,num=0;
    while(f>>lang>>t>>m>>n>>j>>i){
        const auto& k=d.books[lang=="FI"];
        Wire x,y;
        Data::read(f,x.data(),n); Data::read(f,y.data(),n);
        int pref[137]={};
        for(int h=0;h<n;++h){
            assert(y[h]!=(h?y[h-1]:66));
            pref[h+1]=pref[h]+k.step(x[h],t);
        }
        auto a=stream(x.data(),y.data(),n,k,t,m);
        assert(a==Pair(j,i)&&a==canonical(x.data(),y.data(),n,pref,m));
        if(j==n){
            for(auto p:{forward(x.data(),n,k,t,m),backward(x.data(),n,pref,m)})
                assert(p.first<0||y[p.first]==y[p.second]);
        }
        ++num;
    }
    assert(num==144);
    cout<<"Control placements "<<num<<endl;
}
int main(){
    elapsed();
    plants();
    for(int a=1;a<1000;++a){
        all.push_back(a);
        for(int b=0;b<9;++b){
            const auto& y=d.wire[a][b];
            for(int j=1;j<d.len[b];++j)
                for(int i=0;i<j;++i) if(y[i]==y[j]) same[b][j][i].push_back(a);
        }
    }
    ofstream stats(out+"scan.csv"),hits(out+"hits.csv"),scores(out+"coverage.csv");
    ofstream trace(dir+"first.bin",ios::binary);
    stats<<"lang,trigger,m,panel,total,hits,longest,ties,runo,start,earlier,letter_repeat,letter_conflicts,glyph_conflicts,without_tie,null_hits\n";
    hits<<"lang,t,m,panel,packet,runo,start\n";
    scores<<"lang,t,m";
    for(int a=0;a<1000;++a)scores<<","<<a;
    scores<<"\n";
    long long pass1=0,pass2=0;
    for(const auto& k:d.books)for(char t:string("VCA"))for(int m=2;m<=9;++m){
        int cov[1000]={};
        string label=k.lang+","+t+","+to_string(m);
        for(int b=0;b<9;++b){
            int n=d.len[b],total=0,best=-1,ties=0,run=0,start=0,early=0,lr=0,lc=0,gc=0,nt=0;
            int counts[1000]={};
            for(int r=0;r<50;++r){
                const auto& z=k.runs[r];
                vector<int> pref(z.size()+1);
                for(int h=0;h<int(z.size());++h)
                    pref[h+1]=pref[h]+(t=='A'||(t=='C'?k.vowel[z[h]]==0:k.vowel[z[h]]==1));
                for(int s=0;s+n<=int(z.size());++s){
                    ++total;
                    const B* x=z.data()+s;
                    const int* pre=pref.data()+s;
                    auto p=stream(x,d.wire[0][b].data(),n,k,t,m);
                    assert(p==canonical(x,d.wire[0][b].data(),n,pre,m));
                    auto [j,i]=p;
                    trace.put(char(j)); trace.put(char(i));
                    if(j==n){
                        ++counts[0];
                        hits<<label<<","<<b<<",0,"<<r+1<<","<<s<<"\n";
                    }else if(x[i]==x[j])++lc;
                    else ++gc;
                    if(j>best){
                        best=j; ties=0; run=r+1; start=s; early=i;
                        lr=j<n&&x[i]==x[j];
                    }
                    ties+=j==best;
                    auto f=forward(x,n,k,t,m),g=backward(x,n,pre,m);
                    assert((f.first<0)==(g.first<0));
                    nt+=f.first<0;
                    const auto& u=possible(b,f);
                    const auto& v=possible(b,g);
                    pass1+=u.size(); pass2+=v.size();
                    Ids left,right;
                    for(int a:u) if(stream(x,d.wire[a][b].data(),n,k,t,m).first==n)
                        left.push_back(a);
                    for(int a:v) if(canonical(x,d.wire[a][b].data(),n,pre,m).first==n)
                        right.push_back(a);
                    assert(left==right);
                    for(int a:left){
                        ++counts[a];
                        hits<<label<<","<<b<<","<<a<<","<<r+1<<","<<s<<"\n";
                    }
                }
            }
            assert(lc+gc+counts[0]==total);
            for(int a=0;a<1000;++a)cov[a]+=counts[a]>0;
            stats<<label<<","<<b<<","<<total<<","<<counts[0]<<","<<best<<","<<ties<<","<<run<<","<<start<<","<<early<<","<<lr<<","<<lc<<","<<gc<<","<<nt<<","<<accumulate(counts+1,counts+1000,0)<<"\n";
        }
        scores<<label;
        for(int c:cov)scores<<","<<c;
        scores<<endl;
        stats.flush();
        cout<<label<<" "<<elapsed()<<" s, candidates "<<pass1<<" "<<pass2<<endl;
    }
    trace.close(); assert(trace&&stats&&scores&&hits);
}
