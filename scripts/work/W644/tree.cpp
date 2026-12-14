#define REUSE_LIBRARY
#include "reuse.cpp"
#include <map>
#include <numeric>
using Choice=pair<int,int>;
struct Node{
    int a,b,size;
    vector<Node> children;
};
int D,sign;
Choice label(Choice c,int t){
    // Use sentinel D+1 for any tap strictly before time zero.
    int a=c.first>t?D+1:c.first, b=c.second>t?D+1:c.second;
    if(sign<0 && a==b)return {0,0};
    return {a,b};
}
void split(Node& node,vector<Choice> choices,int t){
    node.size=int(choices.size());
    if(t>=D+5)return;
    map<Choice,vector<Choice>> by;
    for(auto c:choices)by[label(c,t)].push_back(c);
    // Verify that each phase partition matches symbolic signed coefficients
    // of the accessible lagged cells, independently of sentinel labels.
    for(auto a:choices)for(auto b:choices){
        bool equivalent=true;
        for(int d=1;d<=min(t,D);d++){
            int u=(a.first==d)+sign*(a.second==d);
            int v=(b.first==d)+sign*(b.second==d);
            if(u!=v){equivalent=false;break;}
        }
        assert((label(a,t)==label(b,t))==equivalent);
    }
    int total=0;
    for(auto &entry:by){
        auto &group=entry.second;
        auto [a,b]=group.front();
        node.children.push_back({a,b,0,{}});
        split(node.children.back(),group,t+5);
        total+=node.children.back().size;
    }
    assert(total==node.size);
    if(t>=D)assert(total==int(by.size()));
}
using Count=uint64_t;
struct Limit {};
auto beginTime=chrono::steady_clock::now();
double seconds(){return chrono::duration<double>(chrono::steady_clock::now()-beginTime).count();}
struct Search{
    Node roots[5];
    Lane prior[148]{};
    // Scalar verification relative to panel zero (continued with zeros).
    int input[136][9]{},check[148][9]{};
    Count histogram[137]{},visits=0,total=1;
    const Node* path[5];
    void walk(int t,Count weight){
        if(t==panels[longest].n){histogram[136]+=weight;return;}
        int phase=t%5;
        auto parent=path[phase];
        if(parent->children.empty()){
            step(t,weight,parent);
        }else{
            Count quotient=weight/parent->size;
            assert(quotient*parent->size==weight);
            for(auto& child:parent->children){
                path[phase]=&child;
                step(t,quotient*child.size,&child);
            }
            path[phase]=parent;
        }
    }
    void step(int t,Count weight,const Node* node){
        if((++visits&1048575)==0 && seconds()>=1200)throw Limit{};
        int j=12+t,a=j-node->a,b=j-node->b;
        Lane v=correct(bank[j]-prior[a]-Lane((short)sign)*prior[b]);
        prior[j]=v;
        bool pass=compatible(v,t);
        // Use uncompressed signed differences, then reduce modulo 83.
        int leader=active[t][0];
        for(int i=1;i<9;i++){
            int value=input[t][i]-check[a][i]-sign*check[b][i];
            check[j][i]=value%83;
        }
        uint64_t bits=(1ull<<41)-1;
        for(int k=0;k<8;k++){
            int i=other[k];
            if(panels[i].n<=t)continue;
            int diff=check[j][i]-check[j][longest];
            assert((diff-v[k])%83==0);
        }
        for(int k=lengths[t]-1;k>=1;k--){
            int d=check[j][active[t][k]]-check[j][leader];
            bits&=anchorMask[(166+d)%83];
        }
        assert((bits!=0)==pass);
        if(pass)walk(t+1,weight);
        else histogram[t]+=weight;
    }
    void solve(){
        vector<Choice> choices;
        for(int a=1;a<=D;a++)for(int b=1;b<=D;b++){
            if(sign>0 ? a>b : (a==b && a!=1))continue;
            choices.push_back({a,b});
        }
        for(int k=0;k<5;k++){
            split(roots[k],choices,k);
            path[k]=&roots[k];
            total*=choices.size();
        }
        for(int t=0;t<panels[longest].n;t++)for(int i=0;i<9;i++)
            input[t][i]=panels[i].y[t]-panels[0].y[t];
        walk(0,total);
        assert(accumulate(histogram,histogram+137,Count(0))==total);
    }
};
void run(int s,int d){
    sign=s;D=d;
    Search tree{};
    bool done=true;
    try{tree.solve();}catch(const Limit&){done=false;}
    cout<<sign<<" "<<done<<" "<<tree.visits<<" "<<tree.total<<" "<<seconds();
    for(auto n:tree.histogram)cout<<" "<<n;
    cout<<endl;
}
int main(int argc,char** argv){
    for(auto& x:palette){cin>>x;pool|=Set83(1)<<x;}
    for(int z=0;z<83;z++)for(int j=0;j<41;j++){
        if((pool>>((z+palette[j])%83))&1){
            rel[z]|=Set83(1)<<palette[j];
            anchorMask[z]|=1ull<<j;
        }
    }
    if(argc>1){
        int n;cin>>n;
        while(n--){
            int s,d;cin>>s>>d;
            readpkt();prepare();
            run(s,d);
        }
    }else{
        readpkt();prepare();
        beginTime=chrono::steady_clock::now();
        run(1,12);
        run(-1,12);
    }
}
