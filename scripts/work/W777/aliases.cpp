// Scalar alias audit, independent of all scorers.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <numeric>
#include <vector>
#include <cstdint>
using namespace std;
using Map=array<uint8_t,83>;
constexpr int64_t p=2147483647;
int64_t next_pm(int64_t v){return v*16807%p;}
int main(){
    array<int,83> counts{};
    for(int delta=1;delta<=(p-1)/82;delta++){
        int64_t z=delta;
        for(int i=82;i>0;i--){
            if(i*min(z,p-z)>=p)break;
            counts[i]++;
            z=next_pm(z);
        }
    }
    for(int i=82;i>0;i--){printf("%d ",counts[i]);if(!counts[i])break;}
    puts("");
    int64_t pre=234899046;
    array<Map,2> base{};
    for(auto& d:base)iota(d.begin(),d.end(),0);
    int64_t v=pre;
    for(int i=82;i>0;i--){
        v=next_pm(v);int j=int((i*v+p/2)/p);
        swap(base[1][i],base[1][j]);
        if(i==74)base[0]=base[1];
    }
    int64_t back=1;
    for(int i=0;i<65536+81;i++)back=back*1407677000%p;
    assert(1407677000LL*16807%p==1);
    v=pre*back%p;
    vector<Map> set;
    set.reserve(524290);
    for(int start=-65617;start<=65618;start++){
        if(start<=-82||start>=9){
            Map s; iota(s.begin(),s.end(),0);
            int64_t temp=v;
            for(int i=82;i>0;i--){
                temp=next_pm(temp);
                swap(s[i],s[(i*temp+p/2)/p]);
            }
            for(int b:{0,1})if(start<=-82||(b==0&&start<=65544)||(b==1&&start>=82)){
                Map f,r;
                for(int i=0;i<83;i++){
                    int a=base[b][i],c=base[b][s[i]];
                    f[a]=c;r[c]=a;
                }
                set.push_back(f);
                set.push_back(r);
            }
        }
        v=next_pm(v);
    }
    sort(set.begin(),set.end());
    auto end=unique(set.begin(),set.end());
    printf("%zu %td\n",set.size(),end-set.begin());
}
