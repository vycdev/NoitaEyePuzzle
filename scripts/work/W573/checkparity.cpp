#include <algorithm>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using M=uint64_t;
M bit(int i){return M(1)<<i;}
#define CHECK_PARITY
#include "parity.h"
int main(){
    int n,k;
    while(cin>>n>>k){
        Parity p;
        for(int i=0;i<n;i++){
            int d,g,b;cin>>d>>g>>b;
            p.edges.push_back({d,g,b});
        }
        cout<<p.solve(0,k,0)<<" "<<p.solve(0,k,1)<<"\n";
    }
}
