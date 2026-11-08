// Necessary frozen-suffix domains, followed by the unchanged exact DFA DFS.
// This is a relaxation: prefix counting is enforced by DFS, never assumed.
// Exact site-set equality caches REJECTIONS only; no named key is discarded
// after an accepted set. In particular this is not a letter-class symmetry.
struct MaskHash{size_t operator()(Bits x)const{return (uint64_t)x^((uint64_t)(x>>64)*0x9e3779b97f4a7c15ULL);}};
