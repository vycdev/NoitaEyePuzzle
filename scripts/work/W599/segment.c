/* Each forced chain ends at a failed constraint or a free choice. */
#include <stdint.h>
static int inv[83];
static int64_t total;
static inline int mod(int a) { return (a+83*200)%83; }
int64_t init(void) {
    for (int i=1;i<83;i++)
        for (int j=1;j<83;j++)
            if ((i*j)%83==1) inv[i]=j;
    return total;
}
int chain(int p,int q,int z,int u,int v,int *len) {
    int n = 0;
    while (u) {
        int w = mod(-q-(z+u)*v)*inv[u]%83;
        int r = (p+v*(2*w+v))%83;
        p=q; q=u; z=w; u=v; v=r;
        if (++total>5000000000LL) return -2;
        n++;
    }
    *len = n;
    return (q+z*v)%83 ? -1 : (p*83+z)*83+v;
}
void branch(int code,int *ends,int *lens) {
    int p=code/6889, z=code/83%83, v=code%83;
    for (int w=0;w<83;w++)
        ends[w]=chain(mod(-z*v),0,w,v,(p+v*(2*w+v))%83,lens+w);
}
