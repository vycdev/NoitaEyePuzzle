#include "tr2087_score.hpp"

extern "C" {
void* tr_create(int n, int readers, int bodies, int word, const int* bounds, const int* glyphs,
                const int* space_pull, int space, const int* extra_pull, int extra) {
    return new tr2087::Score(n, readers, bodies, word, bounds, glyphs, space_pull, space,
                             extra_pull, extra);
}
void tr_destroy(void* handle) { delete static_cast<tr2087::Score*>(handle); }
int tr_score(void* handle, const unsigned char* deck, int mode) {
    return (*static_cast<tr2087::Score*>(handle))(deck, mode);
}
}
