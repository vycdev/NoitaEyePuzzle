// Test the opening split directly before trying other clocks. Follow-up 5.
#define TEST_TIGHT
#include "tight.cpp"
struct Residual {
    const Query& q;
    int split;
    vector<vector<exact::Physical>> clocks;
    int nodes=0,uncovered=0,compatible=0,depth=0,verified=0;
    int counts[96]={};
    int last=-1;
    Residual(const Query& raw,int start):q(raw),split(3-start) {
        for(int t=0;t<q.clocks;t++) {
            clocks.emplace_back();
            for(int m:{0,3,7,5,4,8,2,1,6}) clocks.back().emplace_back(q,m,t);
        }
    }

    bool check(int t,Box b) {
        ++verified;
        if(!exact::contradiction(clocks[t],b)) return false;
        last=t;
        ++counts[t];
        return true;
    }

    void visit(int a,int b,exact::U l,exact::U h,int level=0) {
        ++nodes;
        depth=max(depth,level);
        Box box{a,b,exact::value(l),exact::value(h)};
        if((a==0 || split>0) && check(split,box)) return;
        // Test the assigned H=0 equivalent only once. Even if the cumulative
        // proposal misses it, exact thresholds decide this case.
        int first=q.keep?1:2;
        bool uniform=b<first || l==exact::one;
        bool small=uniform || (a==b && box.high-box.low<.0002f) || l==h;
        // The last failed clock often also certifies a neighboring box.
        // Screen first. On narrow boxes, also check without screening.
        if(last>=0 && last!=split && (small || screen(q,last,box)) && check(last,box)) return;
        for(int t=0;t<96;t++) {
            if(t==split || t==last)continue;
            if(screen(q,t,box) && check(t,box)) return;
        }
        if(small) for(int t=0;t<96;t++) {
            if(t==split || t==last)continue;
            if(check(t,box)) return;
        }
        if(uniform || (l==h && a==b)) {++compatible;return;}
        if(nodes>=30000 || level>=50) {++uncovered;return;}
        float k=box.high-box.low;
        if(a<b && (a==0 || l==h || (a<24 && (b-a)*(1-box.low)>max(1,a)*6*k) ||
                   k<.005f)) {
            int m=a==0 ? first-1 : (a+b)/2;
            assert(a<=m && m<b);
            visit(a,m,l,h,level+1);
            visit(m+1,b,l,h,level+1);
        } else {
            assert(l<h);
            exact::U m=exact::code(.5f*(box.low+box.high));
            if(m<l || m>=h || (l==0 && box.high<.0001f)) m=l+(h-l)/2;
            visit(a,b,l,m,level+1);
            visit(a,b,m+1,h,level+1);
        }
    }
};
int main(){
    int start,keep,size,spread;
    while(cin>>start>>keep>>size>>spread) {
        Query q;
        q.keep=keep;q.clocks=96;
        q.deck.resize(83);
        for(int& v:q.deck)cin>>v;
        q.lines.resize(9);
        for(auto& line:q.lines) {
            line.resize(97);
            for(int& v:line)cin>>v;
        }
        for(int x=0;x<size;x++) q.origins.push_back(spread?83*x/size:x);
        assert(cin);
        Residual trial(q,start);
        trial.visit(0,95,0,exact::one);
        int leaves=accumulate(begin(trial.counts),end(trial.counts),0);
        assert(trial.nodes==2*(leaves+trial.uncovered+trial.compatible)-1);
        cout<<trial.nodes<<" "<<leaves<<" "<<trial.uncovered<<" "<<trial.compatible
            <<" "<<trial.depth<<" "<<trial.verified;
        for(int n:trial.counts)cout<<" "<<n;
        cout<<endl;
    }
}
