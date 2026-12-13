// Maximize sum of nonnegative weights subject to sum over each input set <= 1.
// Floating point only proposes weights. Python checks the resulting bound exactly.
#include <iostream>
#include <vector>
#include <algorithm>
#include <cmath>
using namespace std;
int main(){
    int n,m;
    cin>>n>>m;
    vector<vector<double>> a(m+1,vector<double>(n+1));
    vector<int> row(m),col(n);
    for(int j=0;j<n;j++){col[j]=j;a[m][j]=-1;}
    for(int i=0;i<m;i++){
        row[i]=n+i;a[i][n]=1+1e-5*sin(i+1);
        int k;cin>>k;
        while(k--){int v;cin>>v;a[i][v]=1;}
    }
    for(int iter=0;iter<20000;iter++){
        int s=min_element(a[m].begin(),a[m].begin()+n)-a[m].begin();
        if(a[m][s]>-1e-8)break;
        int r=-1;
        for(int i=0;i<m;i++)if(a[i][s]>1e-8){
            if(r<0 || a[i][n]/a[i][s]<a[r][n]/a[r][s]-1e-11)r=i;
        }
        if(r<0)return 1;
        double f=1/a[r][s];
        a[r][s]=1;
        for(auto& x:a[r])x*=f;
        for(int i=0;i<=m;i++)if(i!=r && abs(a[i][s])>1e-12){
            double x=a[i][s];a[i][s]=0;
            for(int j=0;j<=n;j++)a[i][j]-=x*a[r][j];
        }
        swap(col[s],row[r]);
    }
    vector<double> w(n);
    for(int i=0;i<m;i++)if(row[i]<n)w[row[i]]=a[i][n];
    cout.precision(12);
    for(double x:w)cout<<max(x,0.)<<" ";
    cout<<"\n"; for(int j=0;j<n;j++)if(col[j]>=n && a[m][j]>1e-7)cout<<col[j]-n<<" "<<a[m][j]<<"\n";
}
