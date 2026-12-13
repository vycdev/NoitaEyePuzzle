#define HAND_LIBRARY
#include "onehand.cpp"

#include <string>
struct Joint:Search {
    vector<vector<int>> parts;
    int aSize,goal,initialGoal;
    Mask A,WA=0,WB=0;
    long long tested=0,bNodes=0,dpCount=0;
    // States 0,1,2,3 encode ending AA, AB, BA, BB respectively.
    bool feasible(Mask B){
        dpCount++;
        for(const auto &p:parts){
            int states=15;
            for(int v:p){
                int next=0;
                if(!(A&bit(v))){
                    if(states&5)next|=2;
                    if(states&2)next|=8;
                }
                if(!(B&bit(v))){
                    if(states&10)next|=4;
                    if(states&4)next|=1;
                }
                if(!next)return false;
                states=next;
            }
        }
        return true;
    }
    void visit2(Mask pool,Mask chosen,int count,const Links &G,bool second){
        if(((++nodes)&8191)==0 && double(clock())/CLOCKS_PER_SEC>=until){complete=false;return;}
        if(second)bNodes++;
        int order[83],bound[83],used=0,groups=0;
        Mask rem=pool;
        while(rem){
            Mask clique=rem;groups++;
            while(clique){
                int v=first(clique);
                order[used]=v;bound[used++]=groups;
                rem^=bit(v);clique&=G[v];
            }
        }
        while(used && complete){
            --used;
            int need=second?goal-aSize:(goal+1)/2;
            if(count+bound[used]<need)return;
            int v=order[used];pool^=bit(v);
            Mask next=pool&~G[v],x=chosen|bit(v);
            if(count+1>=need){
                if(!second)prepareB(x,count+1);
                else if(feasible(x)){
                    WA=A;WB=x;goal=aSize+count+2;
                }else continue; // more exclusive ranks cannot repair
            }
            if(second && count+1==aSize)continue;
            if(!next || count+1+sizeOf(next)<need)continue;
            Links H=G;
            for(auto [a,b]:pairs[v]){
                H[a]|=bit(b);H[b]|=bit(a);
            }
            visit2(next,x,count+1,H,second);
        }
    }
#ifdef PACKED
    // Process up to 120 consecutive triple starts. Include a halo of two
    // starts to either side so all forced occurrences are visible.
    struct Block{
        Mask group[11][256]={},owned=0,all=0;
        int rank[128]={};
    };
    vector<Block> blocks;
    void pack(){
        for(auto &p:parts){
            int end=int(p.size())-2;
            for(int start=0;start<end;start+=120){
                blocks.emplace_back();
                auto &b=blocks.back();
                int lo=max(0,start-2),hi=min(end,start+122);
                b.all=bit(hi-lo)-1;
                b.owned=(bit(min(end,start+120)-start)-1)<<(start-lo);
                for(int j=lo;j<hi+2;j++){
                    int v=p[j];
                    b.rank[j-lo]=v;
                    for(int i=0;i<256;i++)if(i&(1<<(v%8)))b.group[v/8][i]|=bit(j-lo);
                }
            }
        }
    }
#endif
    void prepareB(Mask x,int count){
        tested++;
        A=x; aSize=count;
        if(count>=goal && feasible(0)){WA=A; WB=0; goal=count+1;}
        Mask pool=allowed&~A;
        Links G=initial;
#ifdef PACKED
        for(const auto &b:blocks){
            Mask u=0;
            for(int i=0;i<11;i++)u|=b.group[i][int((x>>(8*i))&255)];
            Mask v=u>>1,w=u>>2;
            Mask two=((u&v)|(v&w)|(w&u))&b.all;
            Mask forced=two|(two<<1)|(two<<2);
            Mask todo=b.owned&~(u|v|w)&(forced|(forced>>1)|(forced>>2));
            while(todo){
                int j=first(todo);todo&=todo-1;
                int pattern=(forced>>j)&7;
                if(pattern==7)return;
                int a=b.rank[j+((pattern&1)?((pattern&2)?2:1):0)];
                int c=b.rank[j+((pattern&4)?((pattern&2)?0:1):2)];
                if(a==c)pool&=~bit(a);
                else {G[a]|=bit(c);G[c]|=bit(a);}
            }
        }
#else
        for(const auto &p:parts){
            unsigned char fixed[160]={};
            int len=p.size();
            for(int i=0;i<len;i++)fixed[i]=(x&bit(p[i]))?4:0;
            for(int i=2;i<len;i++){
                if((fixed[i]+fixed[i-1]+fixed[i-2])>=8){
                    for(int j=i-2;j<=i;j++)if(!fixed[j])fixed[j]=1;
                }
            }
            for(int i=2;i<len;i++){
                int num=fixed[i]+fixed[i-1]+fixed[i-2];
                if(!num || num>=4)continue;
                if(num==3)return;
                int a=fixed[i]?fixed[i-1]?p[i-2]:p[i-1]:p[i];
                int b=fixed[i-2]?fixed[i-1]?p[i]:p[i-1]:p[i-2];
                if(a==b)pool&=~bit(a);
                else{G[a]|=bit(b);G[b]|=bit(a);}
            }
        }
#endif
        if(sizeOf(pool)+count>=goal)visit2(pool,0,0,G,true);
    }
    void runJoint(int m,int sec){
        double start=double(clock())/CLOCKS_PER_SEC;until=start+sec;
        int deg[83]={},order[83],code[83];
        parts.resize(m);allowed=bit(n)-1;
        for(auto &p:parts){
            int k;cin>>k;assert(k<=160);p.resize(k);
            for(int &v:p){cin>>v;deg[v]++;}
        }
        for(int i=0;i<n;i++)order[i]=i;
        sort(order,order+n,[&](int a,int b){return deg[a]==deg[b]?a<b:deg[a]<deg[b];});
        if(reverse)std::reverse(order,order+n);
        for(int i=0;i<n;i++)code[order[i]]=i;
        for(auto &p:parts){
            for(int &v:p)v=code[v];
            for(int i=2;i<int(p.size());i++){
                Mask x=bit(p[i])|bit(p[i-1])|bit(p[i-2]);
                int a=first(x);x^=bit(a);
                if(!x){allowed&=~bit(a);continue;}
                int b=first(x);x^=bit(b);
                if(!x){initial[a]|=bit(b);initial[b]|=bit(a);continue;}
                int c=first(x);
                pairs[a].push_back({b,c});pairs[b].push_back({a,c});pairs[c].push_back({a,b});
            }
        }
        // Singleton loops are impossible for either exclusive hand.
#ifdef PACKED
        pack();
#endif
        goal=initialGoal;
        visit2(allowed,0,0,initial,false);
        cout<<complete<<" "<<goal-1<<" "<<nodes<<" "<<tested<<" "<<bNodes<<" "<<dpCount<<" "<<double(clock())/CLOCKS_PER_SEC-start<<" ";
        for(int i=0;i<n;i++)cout<<((WA&bit(code[i]))?'A':(WB&bit(code[i]))?'B':'?');
        cout<<endl;
    }
};
int main(){
    int n,m,k,sec,rev;
    while(cin>>n>>m>>k>>sec>>rev){
        Joint s;s.n=n;s.initialGoal=k;s.reverse=rev;s.runJoint(m,sec);
    }
}
