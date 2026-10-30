#include <gmp.h>
#include <cstdlib>
#include <iostream>
#include <vector>
using namespace std;
struct cpp_int {
 mpz_t z;
 cpp_int(long long x=0){mpz_init_set_si(z,x);}
 cpp_int(const cpp_int&x){mpz_init_set(z,x.z);}
 cpp_int(cpp_int&&x){mpz_init(z);mpz_swap(z,x.z);}
 ~cpp_int(){mpz_clear(z);}
 cpp_int& operator=(const cpp_int&x){mpz_set(z,x.z);return *this;}
 cpp_int& operator=(long long x){mpz_set_si(z,x);return *this;}
 cpp_int& operator+=(const cpp_int&x){mpz_add(z,z,x.z);return *this;}
 cpp_int& operator-=(const cpp_int&x){mpz_sub(z,z,x.z);return *this;}
 cpp_int& operator*=(const cpp_int&x){mpz_mul(z,z,x.z);return *this;}
 cpp_int& operator*=(long long x){mpz_mul_si(z,z,x);return *this;}
 friend cpp_int operator*(const cpp_int&a,const cpp_int&b){cpp_int c;mpz_mul(c.z,a.z,b.z);return c;}
 friend cpp_int operator*(const cpp_int&a,long long b){cpp_int c;mpz_mul_si(c.z,a.z,b);return c;}
 friend cpp_int operator+(const cpp_int&a,const cpp_int&b){cpp_int c;mpz_add(c.z,a.z,b.z);return c;}
 friend cpp_int operator-(const cpp_int&a,long long b){cpp_int c;mpz_sub_ui(c.z,a.z,b);return c;}
 friend ostream& operator<<(ostream&o,const cpp_int&v){char*s=mpz_get_str(nullptr,10,v.z);o<<s;free(s);return o;}
};
using M=vector<cpp_int>;
int n,A;vector<int> r;vector<vector<int>> u;vector<long long> c;long long total,kt;vector<long long> hist;cpp_int qden;
M common(const M&h){M o(n*n);for(int a=0;a<A;a++)if(c[a])for(int i=0;i<n;i++)for(int j=0;j<n;j++)o[i*n+j]+=h[u[a][i]*n+u[a][j]]*c[a];return o;}
M unequal(const M&h){M t(n*n),o(n*n);for(int a=0;a<A;a++)if(c[a])for(int i=0;i<n;i++)for(int j=0;j<n;j++)t[i*n+j]+=h[u[a][i]*n+j]*c[a];for(int b=0;b<A;b++)if(c[b])for(int i=0;i<n;i++)for(int j=0;j<n;j++)o[i*n+j]+=t[i*n+u[b][j]]*c[b];for(int a=0;a<A;a++)if(c[a])for(int i=0;i<n;i++)for(int j=0;j<n;j++)o[i*n+j]-=h[u[a][i]*n+u[a][j]]*(c[a]*c[a]);return o;}
cpp_int rwc(const M&h){cpp_int z=0;for(int a=0;a<A;a++)z+=h[r[a]*n+r[a]]*c[a];return z;}
cpp_int rwu(const M&h){cpp_int z=0;for(int a=0;a<A;a++)for(int b=0;b<A;b++)if(a!=b)z+=h[r[a]*n+r[b]]*(c[a]*c[b]);return z;}
int main(){cin>>n>>A>>kt;r.resize(A);u.assign(A,vector<int>(n));c.resize(A);hist.resize(9);for(auto&x:c)cin>>x;for(int i=1;i<=8;i++)cin>>hist[i];for(auto&x:r)cin>>x;for(auto&v:u)for(auto&x:v)cin>>x;total=0;long long squares=0;for(auto x:c){total+=x;squares+=x*x;}qden=cpp_int(total)*total-squares;M id(n*n);for(int i=0;i<n;i++)id[i*n+i]=1;M d=unequal(id),s=d;for(auto&x:s)x*=hist[1];cpp_int dden=qden,sden=cpp_int(kt)*qden,powtotal=1;long long q=kt-hist[1];for(int l=1;l<=8;l++){
  cout<<l<<" "<<rwu(d)*q<<" "<<dden*qden*kt<<" "<<rwc(s)<<" "<<sden*total<<"\n";
  if(l==8)break;
  M nd=unequal(d),ns=common(s);powtotal*=total;
  for(int i=0;i<n*n;i++)ns[i]=ns[i]*qden+nd[i]*hist[l+1]*powtotal;
  d.swap(nd);s.swap(ns);dden*=qden;sden*=qden*total;q-=hist[l+1];
 }
}
