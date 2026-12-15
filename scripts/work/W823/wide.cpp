#include "streams.hpp"
#include <cmath>
#include <cstring>
// Same column required at all visits to one letter. A single
// occurrence places no restriction when columns may coincide.
struct Index {
    int k,n;
    bool mixed;
    vector<vector<U>> x,second;
    bool free_rank[64]{};
    array<vector<int>,82> at[64];
    double score[65];
    Index(int k,const Stream &q,int ori,const Text &y,bool alt,int stop)
        :k(k),n(y.size()),mixed(ori==2),x(n),second(n){
        vector<I> tape(82*n+83);
        tape[0]=stop;
        for(int i=1;i<int(tape.size());i++)tape[i]=tape[i-1]*16807%modp;
        for(int t=0;t<n;t++){
            free_rank[t]=mixed && y[t]<4;
            for(int a=0;a<=k*t;a++){
                int pos=(mixed?78:81)*t+a;
                int v=(ori?q.list:q.inv)[pos][y[t]],u=v;
                if(mixed){
                    v=q.list[pos][y[t]];u=q.inv[pos][y[t]];
                    if(v<4)v=0;
                    if(u<4)u=0;
                    if(alt && !free_rank[t]){
                        Row r;iota(r.begin(),r.end(),0);
                        for(int i=81;i>=4;i--){
                            int j=(i*tape[pos+82-i]+modp/2)/modp;
                            swap(r[i],r[j]);
                        }
                        int first=r[y[t]],second_pos=find(r.begin(),r.end(),y[t])-r.begin();
                        if(first<4)first=0;
                        if(second_pos<4)second_pos=0;
                        assert(v==first && u==second_pos);
                        v=second_pos;u=first;
                    }
                }
                x[t].push_back(v);
                second[t].push_back(u);
                at[t][v].push_back(a);
                if(u!=v)at[t][u].push_back(a);
            }
        }
        for(int d=0;d<=64;d++)score[d]=log((1.+d*k)*(mixed?2:1)/82.);
    }
    void verify(const U *w,const int *count)const{
        __uint128_t options[30];fill(options,options+30,~__uint128_t(0));
        for(int i=0;i<n;++i){
            assert(i?(count[i]>=count[i-1] && count[i]<=count[i-1]+k):count[i]==0);
            if(free_rank[i])continue;
            int v=x[i][count[i]],u=second[i][count[i]];
            options[w[i]]&=(__uint128_t(1)<<v)|(__uint128_t(1)<<u);
            assert(options[w[i]]);
        }
    }
};
struct Letter{
    int len=0;
    U pos[64];
    double score=0;
};
// A. Insert visits in increasing order for each column. The existing
// neighbor to either side gives the tight allowable count interval.
struct Forward{
    const Index &z;
    int a[64];
    Letter letters[30];
    int order[30],groups;
    const U *w;
    I nodes=0,tracks=0;
    Timer timer;
    Forward(const Index &z,Timer t):z(z),timer(t){}
    bool next(int h,int j,int x,Bits fixed){
        if((++nodes&1048575)==0)timer.check();
        if(h==groups){
            int count[64],v=0;
            for(int t=z.n-1;t>=0;t--){
                if(fixed&bit(t))v=a[t];
                count[t]=v;
                v=max(0,v-z.k);
            }
            // Extend after the last fixed visit and between visits.
            for(int t=1;t<z.n;t++)count[t]=max(count[t-1],count[t]);
            z.verify(w,count);
            return true;
        }
        const auto &g=letters[order[h]];
        if(j==g.len){++tracks;return next(h+1,0,-1,fixed);}
        int t=g.pos[j];
        Bits before=fixed&(bit(t)-1), after=fixed&~through(t);
        int p=before?63-__builtin_clzll(before):0;
        int low=before?a[p]:0,high=low+z.k*(t-p);
        if(after){
            int r=__builtin_ctzll(after);
            low=max(low,a[r]-z.k*(r-t));
            high=min(high,a[r]);
        }
        if(!j){
            for(int u=low;u<=high;u++){
                a[t]=u;
                if(next(h,1,z.x[t][u],fixed|bit(t)))return true;
                if(z.mixed&&z.x[t][u]!=z.second[t][u]&&next(h,1,z.second[t][u],fixed|bit(t)))return true;
            }
        }else{
            const auto &v=z.at[t][x];
            for(int u:v){
                if(u>high)break;
                if(u>=low){a[t]=u;if(next(h,j+1,x,fixed|bit(t)))return true;}
            }
        }
        return false;
    }
    bool run(const U *word){
        w=word;
        for(auto &g:letters)g.len=0;
        for(int t=0;t<z.n;t++){
            if(z.free_rank[t])continue;
            auto &g=letters[w[t]];
            g.score=(g.len?g.score:0)+z.score[t-(g.len?g.pos[g.len-1]:0)];
            g.pos[g.len++]=t;
        }
        groups=0;
        for(int c=0;c<30;c++)if(letters[c].len>=2)order[groups++]=c;
        sort(order,order+groups,[&](int i,int j){return letters[i].score<letters[j].score;});
        return next(0,0,-1,0);
    }
};
// B. Select an earliest count and then trace visits from right to
// left. Propagate actual interval bounds to every clock after a group.
struct Window{
    int lo[64],hi[64];
};
struct Reverse{
    const Index &z;
    int choice[64],previous[64],first[30],last[30],order[30],groups;
    const U *word;
    Timer timer;
    I nodes=0,tracks=0;
    Reverse(const Index &z,Timer t):z(z),timer(t){}
    bool group(int h,const Window &win){
        if(h==groups){z.verify(word,win.lo);return true;}
        int c=order[h],t=first[c];
        for(int a=win.lo[t];a<=win.hi[t];a++){
            choice[t]=a;
            if(back(h,win,last[c],z.x[t][a],a,a+z.k*(last[c]-t)))return true;
            if(z.mixed&&z.x[t][a]!=z.second[t][a]&&
               back(h,win,last[c],z.second[t][a],a,a+z.k*(last[c]-t)))return true;
        }
        return false;
    }
    bool back(int h,const Window &win,int t,int x,int low,int high){
        if((++nodes&1048575)==0)timer.check();
        int c=order[h],start=first[c];
        low=max(low,win.lo[t]);
        high=min(high,win.hi[t]);
        for(int j:z.at[t][x]){
            if(j<low)continue;
            if(j>high)break;
            choice[t]=j;
            int p=previous[t];
            if(p==start){
                ++tracks;
                Window w=win;
                for(int r=last[c];r>=0;r=previous[r])w.lo[r]=w.hi[r]=choice[r];
                for(int r=1;r<z.n;r++){
                    w.lo[r]=max(w.lo[r],w.lo[r-1]);
                    w.hi[r]=min(w.hi[r],w.hi[r-1]+z.k);
                }
                for(int r=z.n-2;r>=0;r--){
                    w.lo[r]=max(w.lo[r],w.lo[r+1]-z.k);
                    w.hi[r]=min(w.hi[r],w.hi[r+1]);
                    assert(w.hi[r]>=w.lo[r]);
                }
                if(group(h+1,w))return true;
            }else{
                int a=choice[start];
                if(back(h,win,p,x,max(a,j-z.k*(t-p)),min(j,a+z.k*(p-start))))return true;
            }
        }
        return false;
    }
    bool run(const U *w){
        word=w;
        Window win{};
        double weight[30]={};
        fill(last,last+30,-1);
        for(int t=0;t<z.n;t++){
            win.hi[t]=z.k*t;
            if(z.free_rank[t])continue;
            int c=w[t];
            previous[t]=last[c];
            if(last[c]<0)first[c]=t;
            weight[c]+=z.score[t-max(0,last[c])];
            last[c]=t;
        }
        groups=0;
        for(int c=0;c<30;c++)if(last[c]>=0 && last[c]>first[c])order[groups++]=c;
        // A different order weighs the final visit too.
        sort(order,order+groups,[&](int a,int b){
            return weight[a]-.005*last[a]<weight[b]-.005*last[b];
        });
        return group(0,win);
    }
};
template<class Rule>void trial(Rule &r,const Text &book,const vector<int> &idx,ofstream &log){
    int ok=0;
    for(int i:idx){
        bool pass=r.run(book.data()+i);
        ok+=pass;log.put(pass);
    }
    cout<<' '<<idx.size()<<' '<<ok<<' '<<r.nodes<<' '<<r.tracks<<' '<<seconds()<<endl;
}
#ifndef W823_LIB
int main(int argc,char **argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc==3);
    Timer tm{350};
    bool alt=string(argv[1])=="B";
    ofstream log(argv[2],ios::binary);
    map<int,Stream> streams;
    int size,num,ncells,n;
    while(cin>>size>>num>>ncells>>n){
        Text book(size);vector<int> idx(num);
        for(auto &v:book){int t;cin>>t;v=t;}
        for(auto &i:idx){cin>>i;assert(i+n<=size);}
        while(ncells--){
            string tag;int stop,dir,k;
            cin>>tag>>stop>>dir>>k;
            Text y(n);
            for(auto &v:y){int t;cin>>t;v=t;}
            assert(cin && k<=12);
            streams.try_emplace(stop,alt,stop,73);
            Index z(k,streams.at(stop),dir,y,alt,stop);
            cout<<tag;
            if(alt){Reverse b(z,tm);trial(b,book,idx,log);}
            else {Forward a(z,tm);trial(a,book,idx,log);}
            tm.check();
        }
    }
    assert(cin.eof()&&log);
}
#endif
