// H. Enumerate once per runo, then update ranges of containing windows.
// Recompute the signed tetragram inventory over the whole exchanged span.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Wide = unsigned __int128;
constexpr int G=26*26*26;
int num[G*26],den[G],diff[G*26];
int pair_id(const char *p){return (p[0]-'A')*26+(p[1]-'A');}
int quad(const char *p){return pair_id(p)*676+pair_id(p+2);}

struct Delta{
    int names[256],n=0;
    void change(const char* x,const char* y){
        int a=quad(x),b=quad(y);
        if(a!=b){
            if(!diff[a]) names[n++]=a;
            --diff[a];
            if(!diff[b]) names[n++]=b;
            ++diff[b];
        }
    }
    int compare(){
        Wide a=1,b=1;
        int terms=0;
        for(int j=0;j<n;++j){
            int q=names[j],r=diff[q];
            diff[q]=0;
            terms+=abs(r);
            for(int k=0;k<abs(r);++k){
                a*=r>0?num[q]:den[q/26];
                b*=r>0?den[q/26]:num[q];
            }
        }
        assert(terms<=8);
        n=0;
        return (a>b?16:0) | (a==b?8:0) | (terms==0?4:0);
    }
};
using Cut=array<int,5>;
struct Track {
    int length;
    vector<array<int,5>> events;
    vector<int> h;
    array<Cut,5> witness;
    int seen=0;
    Track(int n,int size):length(n),events(size-n+2),h(size-n+1){}
    void mark(int a,int b,int flag){
        for(int t=0;t<5;++t) if(flag&(1<<t)){
            ++events[a][t];--events[b+1][t];
        }
    }
    void restrict_copy(int pos,int flag,int i,int j,int k,int l){
        h[pos]|=flag;
        for(int t=0;t<5;++t) if((flag&~seen)&(1<<t)) witness[t]={pos,i-pos,j-pos,k-pos,l-pos};
        seen|=flag;
    }
    void report(int r){
        string flags,copy;
        array<int,5> counts{};
        for(int i=0;i<int(h.size());++i){
            int mask=0;
            for(int t=0;t<5;++t){
                counts[t]+=events[i][t];
                assert(counts[t]>=0);
                if(counts[t]) mask|=1<<t;
            }
            flags.push_back('A'+mask);copy.push_back('A'+h[i]);
        }
        cout<<"m "<<r<<" "<<length<<" "<<flags<<" "<<copy<<"\n";
        for(int t=0;t<5;++t) if(seen&(1<<t)){
            cout<<"w "<<r<<" "<<length<<" "<<t;
            for(int z:witness[t]) cout<<" "<<z;
            cout<<"\n";
        }
    }
};
bool no_long_copy(const string &x,int pos,int n,int i,const string &newpart){
    string a=x.substr(pos,n),b=a;
    b.replace(i-pos,newpart.size(),newpart);
    int w=n/4+1;
    for(int q=0;q+w<=n;++q) if(a.find(b.data()+q,0,w)!=string::npos) return false;
    return true;
}
void scan(const string &s,int runo){
    int L=s.size();
    vector<Track> tracks;
    for(int n:{32,64,96,128}) tracks.emplace_back(n,L);
    vector<int> at[676];
    for(int j=0;j<L-1;++j) at[pair_id(s.data()+j)].push_back(j);
    // Outer cuts i and l. Interior cuts must repeat l and i respectively.
    for(int i=0;i<L-3;++i){
        auto &repeat_i=at[pair_id(s.data()+i)];
        auto first_k=upper_bound(repeat_i.begin(),repeat_i.end(),i);
        if(first_k==repeat_i.end()) continue;
        for(int l=*first_k+1;l+2<=min(L,i+128);++l){
            auto &repeat_l=at[pair_id(s.data()+l)];
            auto first_j=upper_bound(repeat_l.begin(),repeat_l.end(),i);
            for(auto j_it=first_j;*j_it<l;++j_it){
                int j=*j_it;
                for(auto it=lower_bound(first_k,repeat_i.end(),j);it!=repeat_i.end() && *it<l;++it){
                    int k=*it;
                    string y=s.substr(k,l-k)+s.substr(j,k-j)+s.substr(i,j-i)+s.substr(l,2);
                    int d=0;
                    for(int t=0;t<int(y.size());++t) d+=s[i+t]!=y[t];
                    int cached[4]={-1,-1,-1,-1};
                    auto score=[&](bool left,bool right){
                        int &ret=cached[2*left+right];
                        if(ret!=-1) return ret;
                        string alt=(left?s.substr(i-1,1):"")+y+(right?s.substr(l+2,1):"");
                        const char *x=s.data()+i-int(left);
                        Delta delta;
                        for(int t=0;t+3<int(alt.size());++t) delta.change(x+t,alt.data()+t);
                        ret=delta.compare();
                        return ret;
                    };
                    for(auto &tr:tracks){
                        int n=tr.length,cap=n/4-2;
                        int low=max(0,l+2-n),hi=min(i,L-n);
                        if(low>hi) continue;
                        if(d) tr.mark(low,hi,1);
                        if(d*4>=n){
                            int a=low,b=hi;
                            if(a+n==l+2){tr.mark(a,a,2|score(a<i,false));++a;}
                            if(a<=b && b==i){tr.mark(b,b,2|score(false,true));--b;}
                            if(a<=b) tr.mark(a,b,2|score(true,true));
                        }
                        if(max({j-i,k-j,l-k})>cap) continue;
                        int lo=max(low,i-cap),up=min(hi,l+2+cap-n);
                        if(lo>up) continue;
                        for(int pos=lo;pos<=up;++pos){
                            int bits=1;
                            if(d*4>=n && no_long_copy(s,pos,n,i,y))
                                bits|=2|score(pos<i,pos+n>l+2);
                            tr.restrict_copy(pos,bits,i,j,k,l);
                        }
                    }
                }
            }
        }
    }
    for(auto &tr:tracks) tr.report(runo);
}
int main(){
    fill_n(num,G*26,1);fill_n(den,G,26);
    string x;
    for(int i=1;i<=16;++i){
        cin>>x;
        for(int j=0;j+3<int(x.size());++j){
            int k=quad(x.data()+j);
            ++num[k];++den[k/26];
        }
    }
    assert(*max_element(den,den+G)<65536);
    int r=16;
    while(cin>>x){
        scan(x,++r);
        if(double(clock())/CLOCKS_PER_SEC>=895.) return 2;
    }
    assert(r==50);
    cerr<<"native CPU "<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
