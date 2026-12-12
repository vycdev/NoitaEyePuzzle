// Stream packets. Each line of output ends with a sentinel -1.
// Sliding maximal bijections, tracking the last live index of each argument.
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
using namespace std;
using Row = vector<int>;
void scan(const Row &a, const Row &b, int i, int j, int cut, int w) {
    int m=a.size(), n=b.size();
    for (int d=(i==j ? 1 : cut+w-m); d<=n-w-cut; d++) {
        int begin=max(cut,cut-d), end=min(m,n-d);
        array<int,128> ax{},by{};
        // Use positions plus one so zero means never.
        int left=begin;
        auto emit=[&](int right){
            if(right-left>=w)
                cout<<i<<' '<<left<<' '<<j<<' '<<left+d<<' '<<right-left<<' ';
        };
        for(int p=begin;p<end;p++){
            int x=a[p],y=b[p+d],u=ax[x],v=by[y],next=left;
            if(u>left && b[u-1+d]!=y) next=max(next,u);
            if(v>left && a[v-1]!=x) next=max(next,v);
            if(next>left) { emit(p); left=next; }
            ax[x]=by[y]=p+1;
        }
        emit(end);
    }
}
int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int w,k;
    while(cin>>w>>k){
        vector<Row> rows(k);
        for(auto &a:rows){
            int n; cin>>n; a.resize(n);
            for(auto &x:a) cin>>x;
        }
        for(int mode=0;mode<2;mode++){
            for(int i=0;i<k;i++) for(int j=i+mode;j<k;j++){
                int c=0;
                if(mode) while(c<int(min(rows[i].size(),rows[j].size())) &&
                               rows[i][c]==rows[j][c]) ++c;
                scan(rows[i],rows[j],i,j,c,w);
            }
            cout<<"-1 ";
        }
        cout<<endl;
    }
}
