// Full-domain Boolean support tables. No message inputs or key search.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>

constexpr int pairs = 83*83, blocks = pairs+83;
using Support = std::array<unsigned char,blocks>;
using Map = std::array<int,10000>;

// Full synthetic rank categories supplied as 83 digits (0,1,2,3).
// First route: delete out-of-domain nodes from the step permutation.
Map restricted(const Map &step, int n) {
    Map next = step, prev;
    for(int i=0;i<10000;i++) prev[next[i]]=i;
    for(int x=n;x<10000;x++){
        next[prev[x]]=next[x];
        prev[next[x]]=prev[x];
    }
    return next;
}

int main(int argc, char **argv){
    assert(argc==3);
    const bool digits = argv[1][0]=='D';
    int cls[83];
    for(int i=0;i<83;i++){
        cls[i] = argv[2][i]-'0';
        assert(cls[i]>=0 && cls[i]<=3);
    }
    // Independent inverse by subtracting two decimal columns at a time.
    int sub[100][100];
    for(int i=0;i<100;i++) for(int j=0;j<100;j++)
        sub[i][j] = ((10+i/10-j/10)%10)*10+(10+i%10-j%10)%10;
    for(int k=0;k<10000;k++){
        Map step, back;
        for(int x=0;x<10000;x++){
            if(digits){
                int y=0;
                for(int d=1;d<=1000;d*=10) y+=((x/d+k/d)%10)*d;
                step[x]=y;
                back[x]=100*sub[x/100][k/100]+sub[x%100][k%100];
            }else{
                step[x]=(x+k)%10000;
                back[x]=x<k ? x-k+10000 : x-k;
            }
        }
        for(int x=0;x<10000;x++) assert(back[step[x]]==x);
        Support result;
        result.fill(255);
        for(int n:{83,pairs}){
            Map f=restricted(step,n);
            const int bias = n==83 ? pairs : 0;
            for(int x=0;x<n;x++){
                int y=f[x];
                assert(y>=0 && y<n && result[bias+y]==255);
                result[bias+y] = n==83 ? cls[x] : std::max(cls[x/83],cls[x%83]);
            }
            // Direct inverse walk and comparison on the synthetic full domain.
            int visits=0;
            for(int y=0;y<n;y++){
                int x=y;
                do { x=back[x]; ++visits; assert(visits<=10000); } while(x>=n);
                assert(f[x]==y);
                int need=cls[x%83];
                if(n>83 && cls[x/83]>need) need=cls[x/83];
                assert(result[bias+y]==need);
            }
        }
        if(std::fwrite(result.data(),1,blocks,stdout)!=blocks) return 1;
    }
}
