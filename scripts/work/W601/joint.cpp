// Joint within-word permutation test. Use search.h for final feasibility only.
#include "search.h"
#include <map>
#include <bitset>
using List = vector<string>;
struct Panel {
    V x,occ[83];
    int n;
    void read(){
        cin>>n;
        x.resize(n);
        for(int i=0;i<n;i++){
            cin>>x[i];
            if(i)occ[x[i]].push_back(i);
        }
    }
};
Panel panels[9];
struct Prefix {
    string t;
    V pos;
    V order;
    int first[128],freq[128]{},minsize;
    int at[18]{};
    bool used[83]{};
    // For given forced ranks, the earliest available training completion
    // dominates later completions in this necessary test only.
    map<array<int,4>,int> earliest;
    Prefix(string s,V p):t(s),pos(p){
        minsize=pos.back()+1+10;
        fill_n(first,128,-1);
        for(int i=0;i<18;i++){
            int c=s[i];freq[c]++;
            if(first[c]<0)first[c]=i;
        }
        for(char c:string("ETeDRO")){
            if(c=='e'&&freq[c]<2)continue;
            if(c=='O'&&t.back()=='O')continue;
            for(int i=0;i<18;i++)if(t[i]==c)order.push_back(i);
        }
    }
    bool visit(Panel& y,int z,int end){
        if(z==int(order.size())){
            int finish=0;
            for(int j:order)finish=max(finish,at[j]+pos.back()-pos[j]);
            array<int,4> ranks={y.x[at[first['E']]],y.x[at[first['D']]],y.x[at[first['R']]],
                                t.back()=='O'?-1:y.x[at[first['O']]]};
            auto& cutoff=earliest[ranks];
            if(!cutoff || cutoff>finish)cutoff=finish;
            return false;
        }
        int i=order[z],lo=1+pos[i],hi=end-(minsize-10)+1+pos[i];
        for(int j=0;j<z;j++){
            int l=order[j];
            if(l<i)lo=max(lo,at[l]+pos[i]-pos[l]);
            else hi=min(hi,at[l]-pos[l]+pos[i]);
        }
        if(lo>hi)return false;
        int c=t[i];
        if(first[c]!=i){
            for(int h:y.occ[y.x[at[first[c]]]])if(h>=lo && h<=hi){
                at[i]=h;
                if(visit(y,z+1,end))return true;
            }
        }else{
            int suffix=(c=='D'||c=='E'||c=='R')?5:(c=='O'?1:0);
            for(int h=lo;h<=hi;h++){
                int v=y.x[h];
                if(used[v]||int(y.occ[v].size())<freq[c]+(suffix>0))continue;
                int bound=suffix?min(end,y.occ[v].back()-suffix):end;
                if(bound<h+pos.back()-pos[i])continue;
                bool valid=true;
                for(int j=0;j<z;j++){
                    int l=order[j];
                    if(at[l]+pos.back()-pos[l]>bound){valid=false;break;}
                }
                if(!valid)continue;
                at[i]=h;
                used[v]=true;
                bool found=visit(y,z+1,bound);
                used[v]=false;
                if(found)return true;
            }
        }
        return false;
    }
    bool check(Panel& y){
        earliest.clear();visit(y,0,y.n-11);return !earliest.empty();
    }
};
struct Form {
    string t;
    V pos;
};
vector<Form> forms(const string& s,int offset,char previous=' '){
    V seams;
    for(int i=0;i<int(s.size());i++)if(
        (offset==0?(i==4||i==7||i==10):(i==0||i==4))&&s[i]==(i?s[i-1]:previous))
        seams.push_back(i);
    vector<Form> result;
    for(int mask=0;mask<(1<<seams.size());mask++){
        int skip=0;
        string t;
        V pos;
        char prev=previous;
        for(int i=0;i<int(s.size());i++){
            for(int j=0;j<int(seams.size());j++)if(i==seams[j]&&(mask>>j&1)){
                skip++;prev=' ';
            }
            pos.push_back(offset+i+skip);
            char c=s[i]==prev?char(s[i]+32):s[i];
            t+=c;prev=c;
        }
        result.push_back({t,pos});
    }
    return result;
}
struct Ending {
    int index;
    Form form;
    V links;
    int needR=0;
    Ending(int i,Form f):index(i),form(f){
        for(int j=0;j<10;j++){
            auto z=string("EDRO").find(f.t[j]);
            if(z!=string::npos)links.push_back(j*4+z);
            if(f.t[j]=='R')needR++;
        }
    }
    bool possible(Panel& y,const array<int,4>& ranks,int cutoff)const{
        int prev=cutoff,prevpos=17;
        for(int step:links){
            int v=ranks[step%4];
            if(v<0)continue;
            int coord=form.pos[step/4];
            int need=prev+coord-prevpos;
            auto& occ=y.occ[v];
            if(occ.back()<need)return false;
            prev=*lower_bound(occ.begin(),occ.end(),need);
            prevpos=coord;
        }
        return prev+form.pos.back()-prevpos<y.n;
    }
};
vector<Ending> tail[128];
struct Exact {
    int pos[28],prev[128],freq[128]{},order[28],count=0,cell[28];
    char t[28];
    bool occupied[83]{};
    Panel& panel;
    Exact(Panel& y,const Form& f,const Form& g):panel(y){
        for(int i=0;i<28;i++){
            pos[i]=(i<18?f.pos[i]:f.pos.back()-17+g.pos[i-18]);
            int c=t[i]=(i<18?f.t[i]:g.t[i-18]);
            if(!freq[c]++)prev[c]=i;
        }
        // Every possible ending includes D, E, at least one R and one
        // additional R or O except when flags remove the fourth link.
        int bound=0;
        for(int i=18;i<28;i++)bound+=prev[int(t[i])]<18;
        if(bound<4)return;
        for(int c:{'E','R','T','e','D','O','r'})if(freq[c]>1)
            for(int i=0;i<28;i++)if(t[i]==c)order[count++]=i;
        for(int i=0;i<28;i++)if(freq[int(t[i])]==1)order[count++]=i;
        assert(count==28);
    }
    bool run(int depth){
        if(!count)return false;
        if(depth==28)return true;
        if(freq[int(t[order[depth]])]==1){
            int best=999,idx=-1;
            for(int j=depth;j<28;j++){
                int u=order[j],left=pos[u]+1,right=panel.n-1-pos[27]+pos[u];
                for(int h=0;h<depth;h++){
                    int v=order[h];
                    if(v<u)left=max(left,cell[v]+pos[u]-pos[v]);
                    else right=min(right,cell[v]-pos[v]+pos[u]);
                }
                int choices=0;
                for(int v=left;v<=right&&choices<best;v++)choices+=!occupied[panel.x[v]];
                if(!choices)return false;
                if(choices<best){best=choices;idx=j;}
            }
            swap(order[idx],order[depth]);
        }
        int i=order[depth],lo=pos[i]+1,hi=panel.n-1-pos[27]+pos[i];
        for(int j=0;j<depth;j++){
            int u=order[j];
            if(u<i)lo=max(lo,cell[u]+pos[i]-pos[u]);
            else hi=min(hi,cell[u]-pos[u]+pos[i]);
        }
        if(lo>hi)return false;
        int c=t[i];
        if(prev[c]!=i){
            for(int v:panel.occ[panel.x[cell[prev[c]]]])if(v>=lo&&v<=hi){
                cell[i]=v;
                if(run(depth+1))return true;
            }
        }else for(int v=lo;v<=hi;v++){
            int r=panel.x[v];
            if(!occupied[r]&&int(panel.occ[r].size())>=freq[c]){
                occupied[r]=true;cell[i]=v;
                if(run(depth+1))return true;
                occupied[r]=false;
            }
        }
        return false;
    }
};
#ifndef W601_CHECK
long long screens=0,passed=0;
int main(int argc,char** argv){
    auto epoch=Clock::now();
    deadline=epoch+chrono::seconds(1200);
    for(auto& p:panels)p.read();
    List a(216),b(5040),c(2160);
    for(auto z:{&a,&b,&c})for(auto& u:*z)cin>>u;
    assert(cin);
    for(char last:string("TEtLePOR"))for(int k=0;k<int(c.size());k++)
        for(auto& f:forms(c[k],18,last))tail[int(last)].emplace_back(k,f);
    int ownA=find(a.begin(),a.end(),"SEEKTHEEND")-a.begin();
    int ownB=find(b.begin(),b.end(),"TELEPORT")-b.begin();
    int ownC=find(c.begin(),c.end(),"YOURREWARD")-c.begin();
    assert(ownA<216&&ownB<5040&&ownC<2160);
    int lo=stoi(argv[1]),hi=stoi(argv[2]);
    for(int i=lo;i<hi;i++){
        if(Clock::now()>deadline)return 2;
        long long startpairs=0,variants=0,paths=0,success=0;
        int roleA=0,roleB=0,roleC=0;
        for(int j=0;j<int(b.size());j++){
            bitset<2160> hit;
            bool live=false;
            for(auto& f:forms(a[i]+b[j],0)){
                Prefix q(f.t,f.pos);variants++;
                auto& options=tail[int(f.t.back())];
                assert(options.size()>=2160);
                for(auto& y:panels)if(q.check(y)){
                    live=true;paths++;
                    vector<const pair<const array<int,4>,int>*> viable[4];
                    for(auto& kv:q.earliest){
                        auto& occ=y.occ[kv.first[2]];
                        int r=occ.end()-upper_bound(occ.begin(),occ.end(),kv.second);
                        for(int h=1;h<=min(r,3);h++)viable[h].push_back(&kv);
                    }
                    for(auto& z:options){
                        if(hit[z.index])continue;
                        // All mandatory breaks only shift the offset of later cells.
                        bool ok=false;
                        for(auto ptr:viable[z.needR]){
                            auto& kv=*ptr;
                            screens++;
                            if(z.possible(y,kv.first,kv.second)){ok=true;break;}
                        }
                        if(!ok)continue;
                        passed++;
                        Exact full(y,f,z.form);
                        if(full.run(0))hit[z.index]=true;
                    }
                }
            }
            startpairs+=live;
            success+=hit.count();
            if(j==ownB)roleA+=hit[ownC];
            if(i==ownA)roleB+=hit[ownC];
            if(i==ownA && j==ownB){roleC=hit.count();assert(hit[ownC]);}
        }
        cout<<i<<" "<<startpairs<<" "<<variants<<" "<<paths<<" "<<success<<" "<<roleA<<" "<<roleB<<" "<<roleC<<" "<<screens<<" "<<passed<<endl;
    }
    cerr<<chrono::duration<double>(Clock::now()-epoch).count()<<" seconds\n";
}
#endif
