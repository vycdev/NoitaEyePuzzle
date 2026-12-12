// Fast exhaustive six-word scan. All starts use slack coordinates, so order is <=.
// Each bit denotes one possible slack of a cue word.
#include <iostream>
#include <sstream>
#include <string>
#include <cassert>
#include <algorithm>
#include <cstring>
using namespace std;
using Bits = unsigned __int128;
const int W=108;
const int off[]={0,5,8,13,17,22,31};
string name, text;
int body[256], m, pos[6];
struct Table { Bits valid, one, two, three, four; };
Table tab[3][3][W];
Bits right_ok[3][3][W];
int out[3], shortest[3];
bool verbose;
inline int take(Bits &b) {
    unsigned long long low=b;
    int i=low?__builtin_ctzll(low):64+__builtin_ctzll((unsigned long long)(b>>64));
    b &= b-1;
    return i;
}

bool within(int k,int a) {
    for(int i=off[k];i<off[k+1];i++) for(int j=off[k];j<i;j++)
        if(body[a+i]==body[a+j] && text[i]!=text[j]) return false;
    return true;
}
int compare_words(int k,int a,int l,int b) {
    int ties=0;
    for(int j=off[l];j<off[l+1];j++) {
        bool hit=false;
        for(int i=off[k];i<off[k+1];i++) if(body[a+i]==body[b+j]) {
            if(text[i]!=text[j]) return -1;
            hit=true;
        }
        ties+=hit;
    }
    return ties;
}
Bits left_ok[3][3][W];
void prepare() {
    bool valid[6][W];
    for(int i=0;i<6;i++) for(int a=0;a<m;a++) valid[i][a]=within(i,a);
    for(int k=0;k<6;k++) for(int l=k+1;l<6;l++) {
        for(int b=0;b<m;b++) {
            Table t={};
            for(int a=0;a<=b;a++) {
                if(!valid[k][a] || !valid[l][b]) continue;
                int n=compare_words(k,a,l,b);
                if(n<0) continue;
                Bits bit=Bits(1)<<a;
                t.valid |= bit;
                if(n>=1) t.one |= bit;
                if(n>=2) t.two |= bit;
                if(n>=3) t.three |= bit;
                if(n>=4) t.four |= bit;
            }
            if(l<3) left_ok[k][l][b]=t.valid;
            else if(k>=3) right_ok[k-3][l-3][b]=t.valid;
            else tab[k][l-3][b]=t;
        }
    }
}

void verify() {
    int y[31], ties=0;
    for(int k=0;k<6;k++) for(int i=off[k];i<off[k+1];i++) y[i]=body[pos[k]+i];
    for(int i=13;i<31;i++) for(int j=0;j<13;j++) if(y[i]==y[j]) {++ties; break;}
    if(ties<4) return;
    bool ok[3]={true,true,true};
    for(int i=0;i<31;i++) {
        int n=0, split=0, v[5];
        bool seen=false;
        for(int j=0;j<i;j++) if(text[i]==text[j]) {seen=true;break;}
        if(seen) continue;
        for(int j=i;j<31;j++) if(text[i]==text[j]) {
            v[n++]=y[j]; split+=j<13;
        }
        if(n==1) continue;
        for(int r=0;r<2;r++) {
            if(!ok[r+1]) continue;
            bool any=false;
            for(int p=1;p<=n && !any;p++) {
                bool pass=true;
                for(int a=1;a<n;a++) for(int b=0;b<a;b++) {
                    int d=a-b-(r && a>=split && b<split?split:0);
                    if((d%p==0)!=(v[a]==v[b])) pass=false;
                }
                any=pass;
            }
            ok[r+1]=any;
        }
        if(!ok[1]&&!ok[2]) break;
    }
    for(int r=0;r<3;r++) if(ok[r]) {
        ++out[r]; shortest[r]=min(shortest[r],pos[5]-pos[0]);
    }
    if(verbose) {
        cout<<name;
        for(int k=0;k<6;k++) cout<<' '<<pos[k]+off[k]+1;
        cout<<' '<<ties<<' '<<ok[1]<<' '<<ok[2]<<'\n';
    }
}

// Sum thresholds for ties into three different warning words. A warning cell
// may be counted twice across cue words. Verify its true multiplicity later.
inline int combine(int k, Bits *levels) {
    const auto &a=tab[k][0][pos[3]], &b=tab[k][1][pos[4]], &c=tab[k][2][pos[5]];
    Bits valid=a.valid&b.valid&c.valid;
    if(!valid) return -1;
    Bits one=a.one|b.one, two=a.two|b.two|(a.one&b.one);
    Bits g1=valid&(one|c.one);
    levels[0]=valid^g1;
    if(!g1) return 0;
    Bits g2=valid&(two|c.two|(one&c.one));
    levels[1]=g1^g2;
    if(!g2) return 1;
    Bits three=a.three|b.three|(a.one&b.two)|(a.two&b.one);
    Bits g3=valid&(three|c.three|(two&c.one)|(one&c.two));
    levels[2]=g2^g3;
    if(!g3) return 2;
    Bits four=a.four|b.four|(a.one&b.three)|(a.two&b.two)|(a.three&b.one);
    Bits g4=valid&(four|c.four|(three&c.one)|(two&c.two)|(one&c.three));
    levels[3]=g3^g4;
    if(!g4) return 3;
    levels[4]=g4;
    return 4;
}

inline void match_left() {
    Bits a[5],b[5],c[5];
    int x=combine(0,a);
    if(x<0) return;
    int y=combine(1,b);
    if(y<0) return;
    int z=combine(2,c);
    if(z<0 || x+y+z<4) return;
    for(int k=z;k>=max(0,4-x-y);--k) for(Bits u=c[k];u;) {
        int h=pos[2]=take(u);
        for(int j=y;j>=max(0,4-x-k);--j) for(Bits v=b[j]&left_ok[1][2][h];v;) {
            int g=pos[1]=take(v);
            Bits legal=left_ok[0][2][h]&left_ok[0][1][g];
            for(int i=x;i>=max(0,4-j-k);--i) for(Bits w=a[i]&legal;w;) {
                pos[0]=take(w);
                verify();
            }
        }
    }
}

int main(int argc,char**) {
    verbose=argc>1;
    string line;
    while(getline(cin,line)) {
        istringstream row(line);
        row>>name>>text;
        int n=0,y;
        while(row>>y) body[n++]=y;
        m=n-30;
        assert(0<m && m<=W && text.size()==31);
        fill(out,out+3,0);
        fill(shortest,shortest+3,999);
        prepare();
        for(int c=0;c<m;c++) {
            pos[5]=c;
            for(Bits v=right_ok[1][2][c];v;) {
                int b=pos[4]=take(v);
                for(Bits w=right_ok[0][1][b]&right_ok[0][2][c];w;) {
                    pos[3]=take(w);
                    match_left();
                }
            }
        }
        if(!verbose) cout<<name<<' '<<out[0]<<' '<<out[1]<<' '<<out[2]<<' '
                         <<shortest[0]<<' '<<shortest[1]<<' '<<shortest[2]<<'\n';
    }
}
