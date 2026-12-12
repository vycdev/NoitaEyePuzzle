#include <cmath>
#include <algorithm>
#include <vector>
// Dense coefficient multiplication. The two distributions are on
// identical integer supports and use the same total minimum exponent.
extern "C" double overlap(int nf, const int* lengths, const double* u,
                          const double* v, double *error){
    std::vector<double> a{1.},b{1.};
    for(int f=0;f<nf;f++){
        int n=lengths[f];
        std::vector<double> x(a.size()+n-1),y(x.size());
        for(int j=0;j<n;j++) if(u[j] || v[j]){
            for(int i=0;i<int(a.size());i++){
                x[i+j]+=a[i]*u[j];
                y[i+j]+=b[i]*v[j];
            }
        }
        a.swap(x); b.swap(y);
        u+=n; v+=n;
    }
    double p=0,q=0,s=0;
    for(int i=0;i<int(a.size());i++){
        p+=a[i]; q+=b[i]; s+=std::min(a[i],b[i]);
    }
    *error=std::max(std::abs(1-p),std::abs(1-q));
    return s/2.;
}
