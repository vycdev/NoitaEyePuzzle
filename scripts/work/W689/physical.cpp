// Independent physical-list implementation of the sampler specified in
// gummikana/poro d8290a6b source/utils/random/random.{cpp,h} (Petri Purho).
// Offline model. No upstream code compiled or linked.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <limits>
#include <cstdint>
#include <numeric>
using Card = unsigned char;
static_assert(sizeof(float)==4 && std::numeric_limits<float>::is_iec559, "binary32");

extern "C" float uniform(int s) { return float(double(s)*4.656612875e-10); }

// Negative return encodes fall-through (actual result index 0).
extern "C" int sample82(const Card *history, int n, float k, float u) {
    float w[82];
    std::fill_n(w,82,1.f/82);
    for (int j=0; j<n; ++j) {
        assert(history[j]<82);
        w[history[j]] *= k;
    }
    const float sum = std::accumulate(w,w+82,0.f);
    float factor = 1.f/sum;
    for (float &v:w) v *= factor;
    for (int i=0; i<82; ++i) {
        if (w[i]>=u) return i;
        u -= w[i];
    }
    return sum==0 ? -2 : -1;
}

extern "C" int emit(const Card *d, int turn, int prev, const Card *body,
                    int t, int span, bool filter_first, float k, int state) {
    Card order[83], index[83], h[512];
    assert(t<=512 && turn>=0 && turn<83);
    std::rotate_copy(d,d+turn,d+83,order);
    const auto end = std::remove(order,order+83,prev);
    assert(end-order==82);
    for(int j=0;j<82;j++) index[order[j]]=j;
    int count=0;
    for(int j=t-1; j>=0; --j) {
        if(span && (filter_first ? count : t-1-j)>=span) break;
        if(body[j]!=prev) h[count++]=index[body[j]];
    }
    std::reverse(h,h+count);
    int slot=sample82(h,count,k,uniform(state));
    return order[std::max(0,slot)] + (slot<0 ? -slot*83 : 0);
}

extern "C" void image(const Card *d, int prev, const Card *body,
                      int t, int span, bool filter_first, float k, int state, Card *out) {
    for(int r=0;r<83;r++)
        out[r]=emit(d,r,prev,body,t,span,filter_first,k,state);
}
