#include "base.hpp"
#include <map>

#include <random>
#include <cstring>
// Context 0 = ordered edge pair, 1 = spelling, 2 = occurrence,
// 3 = choose direction separately at each word.
struct Word {
    int lo,hi,b[5],first,last,end[2];
    int bank(int h,int a)const{return b[h+(a>>1)];}
};
struct Text{
    vector<Word> w;
    V pos,t[2],phase[3];
    Text(const vector<string> &words){
        map<string,int> ids;
        for(auto &s:words){
            int i=w.size(),a=s[0]-65,b=s.back()-65;
            int k=ids.emplace(s,ids.size()).first->second;
            Word v{int(pos.size()),int(pos.size()+s.size()),{a*32+b,k,i,a,b+32},a,b,{}};
            for(int f=0;f<2;f++){
                int flag=f,last=-1;
                for(char c:s){
                    if(last>=0)flag=(c==last?1-flag:0);
                    t[f].push_back(2*(c-65)+flag);last=c;
                }
                v.end[f]=flag;
            }
            for(int h=0;h<3;h++){
                int start=(i && w.back().b[h]==v.b[h] && w.back().last==a &&
                           !w.back().end[phase[h].back()]);
                phase[h].push_back(start);
            }
            pos.insert(pos.end(),s.size(),i);
            w.push_back(v);
        }
    }
};
constexpr int N=136;
int firstbit(int x){return __builtin_ctz(x);}
struct Crop{
    const Text &z;
    int s,n,k,base,h;
    const V &y;
    const Word *w;
    int a[N],b[N],ok[N],valid[N];
    unsigned char rel[N][N][4];
    int cnt[N],adj[N][N];
    Crop(const Text &t,int start,const V &r):z(t),s(start),n(r.size()),base(t.pos[s]),y(r),w(t.w.data()+base){
        k=z.pos[s+n-1]-base+1;
    }
    int x(int i,int p)const{return z.t[p&1][s+i];}
    // Check an entire word even when only a fragment is visible.
    bool internal(){
        for(int i=0;i<k;i++){
            a[i]=max(0,w[i].lo-s);b[i]=min(n,w[i].hi-s);
            ok[i]=0;
            for(int f=0;f<2;f++){
                bool good=true;
                for(int p=a[i];good && p<b[i];p++)for(int q=a[i];q<p;q++)
                    if((x(p,f)==x(q,f))!=(y[p]==y[q])){good=false;break;}
                if(good)ok[i]|=1<<f;
            }
            if(!ok[i])return false;
        }
        return true;
    }
    bool pair(int i,int p,int j,int q,bool loose){
        bool eq=w[i].bank(h,p)==w[j].bank(h,q);
        if(h==3 && !loose && j==i+1){
            int enter=eq && w[i].last==w[j].first && !w[i].end[p&1];
            if(enter!=(q&1))return false;
        }
        if(eq)for(int u=a[i];u<b[i];u++)for(int v=a[j];v<b[j];v++)
            if((x(u,p)==x(v,q))!=(y[u]==y[v]))return false;
        return true;
    }
    bool dfs(int *d,int left){
        if(!left)return true;
        bool changed;
        do{
            changed=false;
            for(int i=0;i<k;i++)if(d[i])for(int j=0;j<cnt[i];j++){
                int u=adj[i][j];
                if(!d[u])continue;
                int reachable=0;
                for(int m=d[i];m;m&=m-1)reachable|=rel[i][u][firstbit(m)];
                if(d[u]&~reachable){
                    changed=true;
                    if(!(d[u]&=reachable))return false;
                }
            }
            // Remove an option if another allows a superset of every
            // remaining neighbor domain. Retain at least one per word.
            for(int i=0;i<k;i++)if(d[i]&(d[i]-1)){
                for(int m=d[i];m;m&=m-1){
                    int p=firstbit(m);
                    for(int t=d[i]^(1<<p);t;t&=t-1){
                        int q=firstbit(t);bool dominated=true;
                        for(int j=0;j<cnt[i];j++){
                            int u=adj[i][j];
                            if(d[u]&rel[i][u][p]&~rel[i][u][q]){dominated=false;break;}
                        }
                        if(dominated){d[i]^=1<<p;changed=true;break;}
                    }
                }
            }
        }while(changed);
        int i=-1,best=6,degree=-1;
        for(int j=0;j<k;j++)if(d[j]){
            int c=__builtin_popcount(d[j]);
            if(c<best || (c==best && cnt[j]>degree)){best=c;i=j;degree=cnt[j];}
        }
        int next[N];
        for(int mask=d[i];mask;mask&=mask-1){
            int p=firstbit(mask);copy_n(d,k,next);next[i]=0;
            bool go=true;
            for(int r=0;r<cnt[i];r++){
                int j=adj[i][r];
                if(next[j] && !(next[j]&=rel[i][j][p])){go=false;break;}
            }
            if(go && dfs(next,left-1))return true;
        }
        return false;
    }
    bool solve(int mode,bool loose){
        h=mode;
        for(int i=0;i<k;i++){
            valid[i]=ok[i];
            if(h==3)valid[i]*=5;
            else if(!loose)valid[i]&=1<<z.phase[h][base+i];
            if(!valid[i])return false;
            cnt[i]=0;
        }
        if(h==2)return true;
        for(int i=0;i<k;i++)for(int j=i+1;j<k;j++){
            if(h!=3 && w[i].b[h]!=w[j].b[h])continue;
            if(h==3 && (loose || j!=i+1) && w[i].first!=w[j].first && w[i].last!=w[j].last)continue;
            fill_n(rel[i][j],4,0);fill_n(rel[j][i],4,0);
            bool any=false,all=true;
            for(int m=valid[i];m;m&=m-1)for(int l=valid[j];l;l&=l-1){
                int p=firstbit(m),q=firstbit(l);
                if(pair(i,p,j,q,loose)){any=true;rel[i][j][p]|=1<<q;rel[j][i][q]|=1<<p;}
                else all=false;
            }
            if(!any)return false;
            if(!all){adj[i][cnt[i]++]=j;adj[j][cnt[j]++]=i;}
        }
        return dfs(valid,k);
    }
};
// Second implementation uses original word strings and binding tables.
// Recompute the flag within each word and use direct preceding letters
// for the incoming phase on the three fixed tapes.
struct Replay{
    V letters,start,stop,owner,keys[5],t[2],fixed[3];
    int fwd[64][64],back[64][83]; // direction bank only
    Replay(const vector<string> &words){
        map<string,int> ids;
        for(auto &w:words){
            int i=start.size();
            start.push_back(letters.size());
            keys[0].push_back((w.back()-65)*32+w.front()-65);
            if(!ids.count(w))ids[w]=i;
            keys[1].push_back(ids[w]);keys[2].push_back(i);
            keys[3].push_back(w.front()-65);keys[4].push_back(w.back()-65+32);
            for(char c:w){
                int j=letters.size(),u=j;
                while(u>start[i] && letters[u-1]==c)--u;
                letters.push_back(c);owner.push_back(i);
                for(int p=0;p<2;p++)t[p].push_back((c-65)+32*((j-u+(u==start[i]?p:0))%2));
                for(int h=0;h<3;h++){
                    int l=j;
                    while(l && letters[l-1]==c && keys[h][owner[l-1]]==keys[h][i])--l;
                    fixed[h].push_back((c-65)+32*((j-l)%2));
                }
            }
            stop.push_back(letters.size());
        }
        memset(fwd,-1,sizeof(fwd));memset(back,-1,sizeof(back));
    }
    int s,e,last,mode;
    bool freephase;
    const int *y;
    int bind[136][64],rev[136][83],id[136],offset;
    int selected[N];
    bool attempt(int i,int p,int next,int alt){
        int l=max(start[i],s),r=min(stop[i],e);
        int d=p/2,flag=p%2;
        int bank=mode<3?id[i-offset]:keys[3+d][i];
        int *a=mode<3?bind[bank]:fwd[bank];
        int *b=mode<3?rev[bank]:back[bank];
        auto &tape=(!freephase && mode<3)?fixed[mode]:t[flag];
        if(mode==3 && !freephase){
            if(i>offset && selected[i-offset-1]>=0){
                int q=selected[i-offset-1];
                bool entry=(keys[3+q/2][i-1]==bank && t[q%2][l-1]==letters[l]-65);
                if(entry!=flag)return false;
            }
            if(i<last && selected[i-offset+1]>=0){
                int q=selected[i-offset+1];
                bool entry=(keys[3+q/2][i+1]==bank && tape[r-1]==letters[r]-65);
                if(entry!=q%2)return false;
            }
        }
        int changes[64],count=0;
        bool good=true;
        for(int j=l;j<r;j++){
            int u=tape[j],v=y[j-s];
            if(a[u]==-1 && b[v]==-1){a[u]=v;b[v]=u;changes[count++]=u;}
            else if(a[u]!=v || b[v]!=u){good=false;break;}
        }
        if(next>=0 && good){
            selected[i-offset]=p;
            good=attempt(next,alt,-1,-1);
            selected[i-offset]=-1;
        }
        while(count){int u=changes[--count];b[a[u]]=-1;a[u]=-1;}
        return good;
    }
    // Binary split on one concrete option versus its complement.
    // Rebuild forbidden pairs via actual two-way bindings of word fragments.
    unsigned char bad[N*4][N];
    bool dpll(int *avail){
        bool repeat;
        do{
            repeat=false;
            for(int i=0;i<=last-offset;i++)if(avail[i] && !(avail[i]&(avail[i]-1))){
                int v=4*i+firstbit(avail[i]);avail[i]=0;repeat=true;
                for(int j=0;j<=last-offset;j++)if(avail[j]){
                    avail[j]&=~bad[v][j];
                    if(!avail[j])return false;
                }
            }
        }while(repeat);
        int score=0,which=-1;
        for(int i=0;i<=last-offset;i++)if(avail[i]){
            int small=1<<20;
            for(int m=avail[i];m;m&=m-1){
                int v=4*i+firstbit(m),d=0;
                for(int j=0;j<=last-offset;j++)if(avail[j]){
                    int lost=bad[v][j]&avail[j];
                    if(!lost)continue;
                    d+=lost==avail[j]?10000:12*__builtin_popcount(lost)/__builtin_popcount(avail[j]);
                }
                small=min(small,d);
                if(d>score){score=d;which=v;}
            }
            if(!small){avail[i]=0;return dpll(avail);}
        }
        if(!score)return true;
        int other[N];copy_n(avail,last-offset+1,other);
        other[which/4]=1<<(which%4);
        avail[which/4]^=other[which/4];
        return dpll(avail) || dpll(other);
    }
    bool search(){
        int k=last-offset+1,lim=mode==3?4:freephase?2:1,avail[N]={};
        for(int i=0;i<k;i++){
            for(int p=0;p<lim;p++)if(attempt(i+offset,p,-1,-1)){
                avail[i]|=1<<p;fill_n(bad[4*i+p],k,0);
            }
            if(!avail[i])return false;
        }
        for(int i=0;i<k;i++)for(int j=0;j<i;j++){
            if(keys[mode][i+offset]!=keys[mode][j+offset] &&
                (mode!=3 || ((freephase || j+1!=i) && keys[4][i+offset]!=keys[4][j+offset])))continue;
            for(int m=avail[i];m;m&=m-1)for(int q=avail[j];q;q&=q-1){
                int u=firstbit(m),v=firstbit(q);
                if(!attempt(j+offset,v,i+offset,u)){
                    bad[4*i+u][j]|=1<<v;bad[4*j+v][i]|=1<<u;
                }
            }
        }
        return dpll(avail);
    }
    bool local(int j,const V &r){
        s=j;e=s+int(r.size());offset=owner[s];last=owner[e-1];y=r.data();
        for(int i=offset;i<=last;i++){
            int u=max(s,start[i]),v=min(e,stop[i]);
            bool any=false;
            for(int f=0;f<2 && !any;f++){
                int a[64],b[83];
                fill_n(a,64,-1);fill_n(b,83,-1);any=true;
                for(int p=u;p<v;p++){
                    int x=t[f][p],z=y[p-s];
                    if((a[x]>=0 && a[x]!=z)||(b[z]>=0 && b[z]!=x)){any=false;break;}
                    a[x]=z;b[z]=x;
                }
            }
            if(!any)return false;
        }
        return true;
    }
    bool solve(int h,bool loose){
        mode=h;freephase=loose;
        if(h<3)for(int i=offset;i<=last;i++){
            int l=offset;
            while(keys[h][l]!=keys[h][i])l++;
            id[i-offset]=l-offset;
            if(l==i){fill_n(bind[l-offset],64,-1);fill_n(rev[l-offset],83,-1);}
        }
        fill_n(selected,last-offset+1,-1);
        return search();
    }
};
bool brute(const Text &t,int s,const V &y,int h,bool loose){
    int i=t.pos[s],k=t.pos[s+y.size()-1]-i+1;
    for(int mask=0;mask<1<<(k*2);mask++){
        bool ok=true;
        V l,r;
        for(int j=0;j<k;j++){
            auto &w=t.w[i+j];
            int p=(mask>>(2*j))&3;
            if(h!=3 && p>=2){ok=false;break;}
            int d=w.bank(h,p);
            if(!loose && h!=3 && t.phase[h][i+j]!=(p&1)){ok=false;break;}
            if(!loose && h==3 && j){
                int last=l.back();
                if((p&1)!=(last==64*d+2*w.first)){ok=false;break;}
            }
            for(int z=max(s,w.lo);z<min(int(s+y.size()),w.hi);z++){
                l.push_back(64*d+t.t[p&1][z]);r.push_back(d*83+y[z-s]);
            }
        }
        if(ok && prevdist(l)==prevdist(r))return true;
    }
    return false;
}
void tiny(){
    mt19937 gen(63902);
    for(int it=0;it<500;it++){
        vector<string> words(1+gen()%5);
        for(auto &w:words)w=string(1+gen()%5,'A');
        for(auto &w:words)for(auto &c:w)c+=gen()%3;
        Text t(words);Replay z(words);
        int start=gen()%t.pos.size();
        V y(1+gen()%(t.pos.size()-start));
        for(auto &c:y)c=gen()%5;
        Crop crop(t,start,y);
        bool can=crop.internal();
        assert(can==z.local(start,y));
        for(int h=0;h<4;h++)for(int l=0;l<2;l++){
            bool expected=brute(t,start,y,h,l);
            assert(expected==(can && crop.solve(h,l)));
            assert(expected==(can && z.solve(h,l)));
        }
    }
}
void controls(const Text &t,Replay &z,int r){
    for(int h=0;h<4;h++)for(int f=0;f<2;f++){
        int n=panel[r%9].size(),s=(r*739+17)%(t.pos.size()-n+1);
        V y;
        int last=-1,conflict=-1;
        for(int j=t.pos[s];j<=t.pos[s+n-1];j++){
            auto &w=t.w[j];
            int d=w.bank(h,h==3?2*(j%2):0);
            int p=f?(j%2):(h<3?t.phase[h][j]:last==64*d+w.first*2);
            for(int i=w.lo;i<w.hi;i++){
                int x=t.t[p][i];
                last=64*d+x;
                if(i<s || i>=s+n)continue;
                if(i>s && i>w.lo)conflict=i-s;
                y.push_back((x+17*d+13*r)%83);
            }
        }
        assert(conflict>0);
        for(int bad=0;bad<2;bad++){
            if(bad)y[conflict]=y[conflict-1];
            Crop c(t,s,y);
            assert((c.internal() && c.solve(h,f))==!bad);
            assert((z.local(s,y) && z.solve(h,f))==!bad);
        }
    }
}
struct Result {
    int count=0,runo=0,s=0;
    void put(int r,int j){if(!count){runo=r+1;s=j;}count++;}
};
int main(){
    auto start=Clock::now();
    load();tiny();
    ofstream out("results/work/W639/words.tsv");
    out<<"lang panel mode free aligned windows feasible runo offset\n";
    for(auto &book:books){
        Result stats[9][4][2][2];int total[9][2]={};
        for(int r=0;r<50;r++){
            if(r%10==0)cerr<<book.lang<<" "<<r+1<<" start"<<endl;
            Text t(book.runs[r]);Replay z(book.runs[r]);
            controls(t,z,r);
            for(int i=0;i<9;i++){
                auto &y=panel[i];int n=y.size();
                for(int s=0;s+n<=int(t.pos.size());s++){
                    bool whole=t.w[t.pos[s]].lo==s && t.w[t.pos[s+n-1]].hi==s+n;
                    total[i][0]++;total[i][1]+=whole;
                    Crop c(t,s,y);bool can=c.internal();
                    assert(can==z.local(s,y));
                    if(!can)continue;
                    for(int h=0;h<4;h++)for(int l=0;l<2;l++){
                        bool yes=c.solve(h,l);
                        assert(yes==z.solve(h,l));
                        if(h==2 && l)assert(yes);
                        if(yes){
                            stats[i][h][l][0].put(r,s);
                            if(whole)stats[i][h][l][1].put(r,s);
                        }
                    }
                }
            }
        }
        for(int i=0;i<9;i++)for(int h=0;h<4;h++)for(int l=0;l<2;l++)for(int j=0;j<2;j++){
            auto a=stats[i][h][l][j];
            out<<book.lang<<" "<<names[i]<<" "<<vector<string>{"pair","type","occ","choice"}[h]
               <<" "<<l<<" "<<j<<" "<<total[i][j]<<" "<<a.count<<" "<<a.runo<<" "<<a.s<<endl;
        }
        cerr<<book.lang<<" "<<chrono::duration<double>(Clock::now()-start).count()<<" seconds cumulative\n";
    }
}
