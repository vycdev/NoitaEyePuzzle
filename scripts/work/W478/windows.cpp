// Necessary arc constraints for one, two or three distinct panels.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
using B=unsigned __int128;
constexpr B one=1;
int n,pal,buckets;
B full;
struct Point{int b,y;};
using Body=vector<Point>;
vector<Body> packet;
struct Window{B mask[18];};
using List=vector<Window>;
int low(B a){return (uint64_t)a ? __builtin_ctzll(a) : 64+__builtin_ctzll(a>>64);}

bool gap(B points){
    if(!points) return true;
    int first=low(points),last=first;
    while((points&=points-1)){
        int x=low(points);
        if(x-last>n-pal) return true;
        last=x;
    }
    return last-first<pal;
}
bool merge(const Window& a,const Window& b,Window& out,bool direct){
    for(int j=0;j<buckets;j++){
        if(direct){
            out.mask[j]=a.mask[j]|b.mask[j];
            if(!gap(out.mask[j])) return false;
        }else{
            out.mask[j]=a.mask[j]&b.mask[j];
            if(!out.mask[j]) return false;
        }
    }
    return true;
}
bool qualify(int len,int need,bool direct){
    vector<List> lists;
    for(auto& row:packet){
        List options;
        for(int start=0;start+len<=row.size();start++){
            Window w{};
            if(!direct) fill(w.mask,w.mask+buckets,full);
            bool pass=true;
            for(int i=start;i<start+len;i++){
                auto q=row[i];
                if(direct) w.mask[q.b]|=one<<q.y;
                else{
                    B run=(one<<pal)-1;
                    // Which interval origins can include this projected point?
                    int d=(q.y+n+1-pal)%n;
                    w.mask[q.b]&=((run<<d)|(run>>(n-d)))&full;
                    if(!w.mask[q.b]){pass=false;break;}
                }
            }
            if(direct) for(int b=0;b<buckets;b++) if(!gap(w.mask[b])){pass=false;break;}
            if(pass){
                if(need==1) return true;
                options.push_back(w);
            }
        }
        if(!options.empty()) lists.push_back(std::move(options));
    }
    if(lists.size()<need) return false;
    Window u{},v{};
    for(int i=0;i<lists.size();i++) for(int j=i+1;j<lists.size();j++)
        for(auto& a:lists[i]) for(auto& b:lists[j]) if(merge(a,b,u,direct)){
            if(need==2) return true;
            for(int k=j+1;k<lists.size();k++)
                for(auto& c:lists[k]) if(merge(u,c,v,direct)) return true;
        }
    return false;
}
int limit(int need){
    int lo=0,hi=1;
    for(auto& r:packet) hi=max(hi,int(r.size())+1);
    while(hi>lo+1){
        int mid=(hi+lo)/2;
        if(qualify(mid,need,false)) lo=mid;
        else hi=mid;
    }
    assert(qualify(lo,need,true) && !qualify(hi,need,true));
    return lo;
}

// Track occupancy of every circular arc as the second start moves by one.
struct Slide{
    int counts[18][83]={},peak[18]={},size=0,good=0;
    void change(Point x,int d){
        int* h=counts[x.b];
        int top=0;
        for(int i=0;i<n;i++){
            h[i]+=d*((x.y+n-i)%n<pal);
            top=max(top,h[i]);
        }
        good+=top-peak[x.b];peak[x.b]=top;size+=d;
    }
    int cost(){return size-good;}
};
int sweep(int* y,int len){
    sort(y,y+len);
    int best=0;
    for(int i=0,end=0;i<len;i++){
        while(end<i+len && y[end%len]+(end>=len?n:0)-y[i]<pal) end++;
        best=max(best,end-i);
    }
    return len-best;
}
// Independent route, build each bucket's sorted coordinates. A partial
// cost already as high as the best cannot improve the minimum.
struct Sample{
    int y[18][96],len[18]={};
    void add(Point x){y[x.b][len[x.b]++]=x.y;}
    int score(const Sample& other,int cutoff)const{
        int q[96],loss=0;
        for(int b=0;b<buckets;b++){
            if(len[b]+other.len[b]<2) continue;
            copy_n(y[b],len[b],q);
            copy_n(other.y[b],other.len[b],q+len[b]);
            loss+=sweep(q,len[b]+other.len[b]);
            if(loss>=cutoff) break;
        }
        return loss;
    }
};
void minimums(int length){
    int u[9],d[9][9];
    vector<vector<Sample>> parts(packet.size());
    for(int i=0;i<packet.size();i++){
        auto& a=packet[i];
        assert(a.size()>=length);
        u[i]=length;
        for(int start=0;start+length<=a.size();start++){
            Sample sample;
            Slide f;
            for(int j=start;j<start+length;j++){sample.add(a[j]);f.change(a[j],1);}
            assert(f.cost()==sample.score(Sample(),length+1));
            u[i]=min(u[i],f.cost());
            parts[i].push_back(sample);
        }
    }
    for(int i=0;i<packet.size();i++) for(int j=i+1;j<packet.size();j++){
        auto& a=packet[i];auto& b=packet[j];
        int best=length*2;
        for(int s=0;s+length<=a.size();s++){
            Slide f;
            for(int k=0;k<length;k++){f.change(a[s+k],1);f.change(b[k],1);}
            best=min(best,f.cost());
            for(int t=length;t<b.size();t++){
                f.change(b[t-length],-1);f.change(b[t],1);
                best=min(best,f.cost());
            }
        }
        int other=length*2;
        for(auto& x:parts[i]) for(auto& y:parts[j]) other=min(other,x.score(y,other));
        assert(best==other && best>=u[i]+u[j]);
        d[i][j]=best;
    }
    int one_min=3*length,two_min=one_min;
    for(int i=0;i<packet.size();i++) for(int j=i+1;j<packet.size();j++)
        for(int k=j+1;k<packet.size();k++){
            one_min=min(one_min,u[i]+u[j]+u[k]);
            two_min=min(two_min,(d[i][j]+d[i][k]+d[j][k]+1)/2);
        }
    cout<<" "<<one_min<<" "<<two_min;
}
int main(){
    int rows,do_pairs;
    while(cin>>n>>pal>>buckets>>rows>>do_pairs){
        assert(n<=83 && pal<=n && buckets<=18 && rows<=9);
        full=(one<<n)-1;
        packet.assign(rows,Body());
        for(auto& r:packet){
            int len;cin>>len;
            while(len--){
                Point x;cin>>x.b>>x.y;
                assert(x.b>=0 && x.b<buckets && x.y>=0 && x.y<n);
                r.push_back(x);
            }
        }
        cout<<limit(1)<<" "<<limit(2)<<" "<<limit(3);
        if(do_pairs) for(int l:{24,36,48}) minimums(l);
        cout<<endl;
    }
}
