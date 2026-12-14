#define RANGE_TEST
#include "radius.cpp"
long long checks=0;
void visit(Range w,int h,int t,int n,int left,const std::vector<Bits>& choices){
    int counts=0;
    for(Bits seen:choices) counts|=1<<pop(seen);
    assert(counts==((1<<(w.high()+1))-(1<<w.low())));
    ++checks;
    if(!left)return;
    for(int a=0;a<n;a++)for(int b=a;b<=a+1 && b<n;b++){
        auto child=w;
        std::vector<Bits> dest;
        for(auto old:choices)for(int j=a;j<=b;j++)
            if(j!=t) dest.push_back(j==h?old:old|bit(j));
        assert(child.add(a,b,h,t)==!dest.empty());
        if(!dest.empty())visit(child,h,t,n,left-1,dest);
    }
}
int main(){
    for(int n:{3,4,5,6})for(int h=0;h<=n;h++)for(int t=0;t<n;t++)if(h!=t)
        visit(Range(),h,t,n,5,{0});
    printf("%lld\n",checks);
}
