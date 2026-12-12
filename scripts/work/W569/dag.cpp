// Track only subset edges that still occur on a feasible path.
// A new equality constraint can delete paths but cannot add one.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
struct Limit{};
struct Graph{
    int edges[512],minimum[512];
    vector<int> states;
};
struct Solver{
    int rev,m,k,n,all;
    int need[20]={},avail[83]={},t[201],labels[20],length[9];
    int step[9][151][83],back[9][151][83];
    int next[201],prev[201],match[201];
    int fc[9][201]={},bc[9][201]={};
    long long nodes=0;
    Clock::time_point start=Clock::now();
    int go(int w,int a){
        int &val=fc[w][a];
        int stamp=nodes%1000000+1;
        if(val/256==stamp)return val%256;
        int j=0;
        while(a<m){
            int i=next[a];
            j+=i-a;
            if(j>=length[w]){a=i+length[w]-j;break;}
            if(i==m){a=m;break;}
            j=step[w][j][match[i]];
            if(j==length[w]){a=i;break;}
            ++j;
            a=i+1;
        }
        val=stamp*256+a;
        return a;
    }
    int undo(int w,int b){
        int &val=bc[w][b];
        int stamp=nodes%1000000+1;
        if(val/256==stamp)return val%256;
        int j=length[w];
        while(b>0){
            int i=prev[b];
            j-=b-i;
            if(j<=0){b=i-j;break;}
            if(!i){b=0;break;}
            j=back[w][j][match[i-1]];
            if(j<0){b=i;break;}
            b=i-1;
        }
        val=stamp*256+b;
        return b;
    }
    bool prune(int h,const Graph &parent,Graph &out){
        if(nodes%1000000==0){
            for(auto &a:fc)fill(a,a+201,0);
            for(auto &a:bc)fill(a,a+201,0);
        }
        next[m]=m;
        for(int i=m-1;i>=0;--i){
            if(t[i]>=0 && t[i]<h){
                match[i]=labels[t[i]];
                next[i]=i;
            }else next[i]=next[i+1];
        }
        int reach[512];
        reach[0]=0;
        for(int s:parent.states){
            if(!s)continue;
            int best=-1;
            for(int q=parent.edges[s];q;q&=q-1){
                int j=__builtin_ctz(q),a=reach[s^(1<<j)];
                if(a>=0)best=max(best,go(j,a));
            }
            reach[s]=best>=parent.minimum[s]?best:-1;
        }
        if(reach[all]<m)return false;
        if(h==k)return true;
        prev[0]=0;
        for(int i=1;i<=m;++i)prev[i]=next[i-1]==i-1?i:prev[i-1];
        for(int s:parent.states)out.minimum[s]=m+1;
        out.minimum[all]=m;
        out.states.clear();
        for(auto it=parent.states.rbegin();it!=parent.states.rend();++it){
            int s=*it;
            if(reach[s]<out.minimum[s])continue;
            out.states.push_back(s);
            int keep=0;
            for(int q=parent.edges[s];q;q&=q-1){
                int j=__builtin_ctz(q),p=s^(1<<j);
                if(reach[p]<0)continue;
                int a=undo(j,out.minimum[s]);
                if(a<=reach[p]){
                    keep|=1<<j;
                    out.minimum[p]=min(out.minimum[p],a);
                }
            }
            out.edges[s]=keep;
        }
        reverse(out.states.begin(),out.states.end());
        assert(out.states.front()==0);
        return true;
    }
    bool visit(int h,const Graph &g){
        Graph child;
        for(int j=0;j<83;++j){
            int c=rev?82-(j+h)%83:(j+h)%83;
            if(avail[c]<need[h])continue;
            labels[h]=c;
            if(++nodes>500000000 || (!(nodes%16384) && Clock::now()-start>chrono::seconds(900)))throw Limit();
            if(!prune(h+1,g,child))continue;
            if(h+1==k)return true;
            avail[c]-=need[h];
            if(visit(h+1,child))return true;
            avail[c]+=need[h];
        }
        return false;
    }
    void witness(){
        // Reconstruct from the original panels with no subset or jump tables.
        vector<int> order(n);
        iota(order.begin(),order.end(),0);
        do{
            vector<int> idx;
            int p=0;
            for(int j:order)for(int c:raw[j]){
                int i=idx.size();
                if(i<m && (t[i]<0 || labels[t[i]]==c))idx.push_back(p);
                ++p;
            }
            if(int(idx.size())==m){
                for(int j:order)cout<<j<<" ";
                for(int a:idx)cout<<a<<" ";
                cout<<endl;
                return;
            }
        }while(next_permutation(order.begin(),order.end()));
        assert(false);
    }
    vector<vector<int>> raw;
    void run(bool audit){
        assert(m<=200 && k<=20 && n<=9);
        for(int i=0;i<m;i++){
            cin>>t[i];
            if(t[i]>=0)++need[t[i]];
        }
        if(rev)reverse(t,t+m);
        for(int j=0;j<n;j++){
            int l;cin>>l;length[j]=l;assert(l<=150);
            vector<int> v(l);
            for(int &x:v){cin>>x;++avail[x];}
            if(audit)raw.push_back(v);
            if(rev)reverse(v.begin(),v.end());
            fill(step[j][l],step[j][l]+83,l);
            fill(back[j][0],back[j][0]+83,-1);
            for(int p=l-1;p>=0;p--){
                copy(step[j][p+1],step[j][p+1]+83,step[j][p]);
                step[j][p][v[p]]=p;
            }
            for(int p=0;p<l;p++){
                copy(back[j][p],back[j][p]+83,back[j][p+1]);
                back[j][p+1][v[p]]=p;
            }
        }
        Graph g;
        all=(1<<n)-1;
        for(int i=0;i<=all;++i){
            g.states.push_back(i);g.minimum[i]=0;g.edges[i]=i;
        }
        int result=-1;
        try{result=visit(0,g);}catch(Limit&){}
        cout<<result<<" "<<nodes<<" "<<chrono::duration<double>(Clock::now()-start).count()<<endl;
        if(audit && result==1)witness();
    }
};
int main(int argc,char**){
    while(true){
        Solver s;
        if(!(cin>>s.rev>>s.m>>s.k>>s.n))break;
        s.run(argc>1);
    }
}
