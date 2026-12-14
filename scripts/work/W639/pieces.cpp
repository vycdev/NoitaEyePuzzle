#include "base.hpp"
#include <random>
#include <tuple>
using Spec=array<int,3>;
struct Profile {
    int count[83]={},hist[136]={};
    Profile(const V &y){
        for(int x:y)count[x]++;
        for(int x:count)if(x)hist[x]++;
    }
};
// Represent each allowed unordered split by its smaller side.
bool descend(const vector<Spec> &options,int j,int *freq,int minimum=0){
    if(j==int(options.size()))return true;
    auto [t,lo,hi]=options[j];
    for(int x=max(minimum,lo);x<=hi;x++){
        int y=t-x;
        if(!freq[y] || (x && freq[x]<1+(x==y)))continue;
        if(x)--freq[x];
        --freq[y];
        bool repeat=j+1<int(options.size()) && options[j+1]==options[j];
        if(descend(options,j+1,freq,repeat?x:0))return true;
        if(x)++freq[x];
        ++freq[y];
    }
    return false;
}
bool profile(const vector<Spec> &spec,const Profile &target){
    int freq[136];copy_n(target.hist,136,freq);
    vector<Spec> opts;
    for(auto [t,l,h]:spec){
        int lo=min(l,t-h),hi=(2*h<t?h:2*l>t?t-l:t/2);
        if(lo==hi){
            if(--freq[t-lo]<0)return false;
            if(lo && --freq[lo]<0)return false;
        }else opts.push_back({t,lo,hi});
    }
    sort(opts.rbegin(),opts.rend());
    return descend(opts,0,freq);
}
// Independently take the largest unconsumed frequency. Try every
// still available class total containing this part in either orientation.
bool take(vector<Spec> &pool,int *hist,int largest){
    while(largest && !hist[largest])largest--;
    if(!largest)return pool.empty();
    --hist[largest];
    for(int i=0;i<int(pool.size());i++){
        auto [t,l,h]=pool[i];int other=t-largest;
        if(other<0 || other>largest || (other && !hist[other]))continue;
        if(!((l<=other && other<=h)||(l<=largest && largest<=h)))continue;
        if(find(pool.begin(),pool.begin()+i,pool[i])!=pool.begin()+i)continue;
        swap(pool[i],pool.back());auto last=pool.back();pool.pop_back();
        if(other)--hist[other];
        if(take(pool,hist,largest))return true;
        if(other)++hist[other];
        pool.push_back(last);swap(pool[i],pool.back());
    }
    ++hist[largest];return false;
}
bool replay(const vector<Spec> &spec,const Profile &target){
    int hist[136];copy_n(target.hist,136,hist);
    vector<Spec> pool;
    for(auto [t,l,h]:spec){
        if(t==1 || l==h || (l+1==h && l+h==t)){
            if(l && --hist[l]<0)return false;
            if(t-l && --hist[t-l]<0)return false;
        }else pool.push_back({t,l,h});
    }
    return take(pool,hist,135);
}
struct Tape{
    V token,plain,flip;
    const Run &u;
    Tape(const Run &r,int a,const V &v):u(r){
        auto e=u.edge(a,v);
        int start=0;
        for(int j=0;j<int(e.size());j++){
            token.push_back(e[j]*32+u.c[j]);
            if(u.br[j] || u.c[j]!=u.c[j-1])start=j;
            plain.push_back((j-start)%2);
            flip.push_back((j-start+u.br[start])%2);
        }
    }
};
struct Window{
    const Tape &t;int s,n;
    V ids,classes,br;
    vector<Spec> spec;
    Window(const Tape &t,int s,int n):t(t),s(s),n(n){
        int index[1024];fill_n(index,1024,-1);
        for(int j=s;j<s+n;j++){
            if(j==s || t.u.br[j])br.push_back(j);
            int k=t.token[j];
            if(index[k]<0){
                index[k]=spec.size();
                classes.push_back(k);spec.push_back({0,0,0});
            }
            int i=index[k];ids.push_back(i);spec[i][0]++;
            if(!t.plain[j]){spec[i][1]++;spec[i][2]++;}
        }
        br.push_back(s+n);
        for(int k=1;k<int(br.size());k++){
            int l=br[k-1],r=br[k],i=ids[l-s];
            int delta=0;
            for(int j=l;j<r;j++)if(t.flip[j]!=t.plain[j]){
                assert(ids[j-s]==i);delta+=t.plain[j]-t.flip[j];
            }
            assert(abs(delta)<=1);
            spec[i][1]+=min(0,delta);spec[i][2]+=max(0,delta);
        }
    }
    // Count each visible piece separately using a fresh phase walk from
    // the beginning of its original word, even if the word was clipped.
    vector<Spec> second()const{
        vector<Spec> alt(spec.size(),{0,0,0});
        for(int k=1;k<int(br.size());k++){
            int l=br[k-1],r=br[k],first=l;
            while(!t.u.br[first])first--;
            int a=0,b=1;
            for(int j=first;j<r;j++){
                if(j>first){
                    bool same=t.u.c[j]==t.u.c[j-1];
                    a=same?!a:0;b=same?!b:0;
                }
                if(j<l)continue;
                assert(a==t.plain[j] && b==t.flip[j]);
                int i=ids[j-s];alt[i][0]++;
                if(a==b){alt[i][1]+=1-a;alt[i][2]+=1-a;}
                else if(j==l || j+1==r || t.u.c[j+1]!=t.u.c[j]){
                    // Differing flags in this visible leading run
                    // contribute floor(length/2)..ceil(length/2).
                    if(j+1==r || t.u.c[j+1]!=t.u.c[j]){
                        alt[i][1]+=(j+1-l)/2;alt[i][2]+=(j+2-l)/2;
                    }
                }
            }
        }
        return alt;
    }
    int fixed(int l,int r,int i,int f)const{
        int a=0,b=0;
        for(int j=l;j<r;j++)if(ids[j-s]==i){a+=!t.plain[j];b+=!t.flip[j];}
        return (f?b:a)-min(a,b);
    }
    bool fits(int l,int r,const V &y,const Profile &p,bool direct)const{
        for(int f:{0,1}){
            const auto &flags=f?t.flip:t.plain;
            V tok,lo,hi,total;
            for(int j=l;j<r;j++){
                int i=ids[j-s],low=0,high=0;
                if(direct){
                    for(int k=1;k<int(br.size());k++){
                        int a=0,b=0;
                        for(int q=br[k-1];q<br[k];q++)if(ids[q-s]==i){
                            a+=!t.plain[q];b+=!t.flip[q];
                        }
                        if(br[k-1]==l)a=b=f?b:a;
                        low+=min(a,b);high+=max(a,b);
                    }
                }else{
                    low=spec[i][1]+fixed(l,r,i,f);
                    high=spec[i][2]-fixed(l,r,i,!f);
                }
                tok.push_back(2*i+flags[j]);lo.push_back(low);hi.push_back(high);total.push_back(spec[i][0]);
            }
            for(int pos=0;pos+r-l<=n;pos++){
                int m[272],back[83],implied[136];
                if(!direct){fill_n(m,272,-1);fill_n(back,83,-1);fill_n(implied,136,-1);}
                bool ok=true;
                for(int j=0;j<r-l && ok;j++){
                    int x=tok[j],z=y[pos+j],u=x/2;
                    int c=x%2?total[j]-p.count[z]:p.count[z];
                    if(c<lo[j] || c>hi[j]){ok=false;break;}
                    if(direct){
                        for(int v=0;v<j;v++){
                            if((tok[v]==x)!=(y[pos+v]==z))ok=false;
                            if(tok[v]==(x^1) && p.count[z]+p.count[y[pos+v]]!=total[j])ok=false;
                        }
                    }else{
                        if((m[x]>=0 && m[x]!=z)||(back[z]>=0 && back[z]!=x)||
                            (implied[u]>=0 && implied[u]!=c))ok=false;
                        m[x]=z;back[z]=x;implied[u]=c;
                    }
                }
                if(ok)return true;
            }
        }
        return false;
    }
    bool possible(const V &y,const Profile &p)const{
        for(int i=1;i<int(br.size());i++){
            int l=br[i-1],r=br[i];
            bool ok=fits(l,r,y,p,false);assert(ok==fits(l,r,y,p,true));
            if(!ok)return false;
        }
        return true;
    }
    bool test(const V &y,const Profile &p,bool &passed)const{
        auto other=second();assert(other==spec);
        passed=profile(spec,p);assert(passed==replay(other,p));
        return passed && possible(y,p);
    }
};
void tests(){
    mt19937 gen(63913);
    for(int rep=0;rep<1000;rep++){
        vector<string> words(1+gen()%7);
        for(auto &w:words){w.assign(1+gen()%5,'A');for(auto &u:w)u+=gen()%4;}
        Run r(words);Tape t(r,rep%4,{1,0,0,0});
        int s=gen()%r.c.size(),n=1+gen()%(r.c.size()-s);
        Window w(t,s,n);V y(n);for(int &x:y)x=gen()%7;
        Profile p(y);bool found=false;
        for(int m=0;m<(1<<words.size());m++){
            int a[2048]={},h[136]={};
            for(int j=s;j<s+n;j++)a[2*t.token[j]+((m>>r.word[j]&1)?t.flip[j]:t.plain[j])]++;
            for(int c:a)if(c)h[c]++;
            if(equal(h,h+136,p.hist))found=true;
        }
        bool ok;w.test(y,p,ok);assert(ok==found);
    }
}
int main(int argc,char **argv){
    assert(argc==2);auto start=Clock::now();load();tests();
    auto &b=books[stoi(argv[1])];
    ofstream out("results/work/W639/pieces"+b.lang+".tsv");
    out<<"lang arm panel starts profile intact runo start\n";
    mt19937 g(63913);
    for(int a=0;a<4;a++){
        int cnt[9]={},profiles[9]={},intact[9]={},ro[9]={},so[9]={};
        for(int r=0;r<50;r++){
            Run u(b.runs[r]);Tape t(u,a,b.vowel);
            for(auto &p:b.plants[a])if(p.r==r){
                Window w(t,p.s,p.n);
                bool ok;
                assert(w.test(p.y,Profile(p.y),ok));
                V order(w.br.size()-1),z;
                iota(order.begin(),order.end(),0);shuffle(order.begin(),order.end(),g);
                for(int k:order)for(int j=w.br[k];j<w.br[k+1];j++)z.push_back(p.y[j-p.s]);
                assert(w.test(z,Profile(z),ok));
            }
            for(int i:{2,5}){
                auto &y=panel[i];Profile p(y);int n=y.size();
                for(int s=0;s+n<=int(u.c.size());s++){
                    Window w(t,s,n);bool ok;
                    if(w.test(y,p,ok)){
                        if(!intact[i]){ro[i]=r+1;so[i]=s;}
                        intact[i]++;
                    }
                    profiles[i]+=ok;cnt[i]++;
                }
            }
            if(chrono::duration<double>(Clock::now()-start).count()>=480){cerr<<"cap "<<a<<" "<<r<<endl;return 2;}
        }
        for(int i:{2,5})out<<b.lang<<" "<<arms[a]<<" "<<names[i]<<" "<<cnt[i]<<" "<<profiles[i]<<" "
            <<intact[i]<<" "<<ro[i]<<" "<<(intact[i]?so[i]:-1)<<endl;
        cerr<<b.lang<<arms[a]<<" "<<chrono::duration<double>(Clock::now()-start).count()<<" seconds cumulative\n";
    }
}
