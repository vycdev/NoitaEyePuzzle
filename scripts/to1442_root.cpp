// Run the pinned 1420 root propagation in the watched CP-SAT worker.
#define MB1405_AUDIT
#include "to1442_root_export.cpp"

extern "C" int to1442_root(const char* input, const char* output) {
    char program[] = "to1442_root";
    char mode[] = "root";
    char* argv[] = {program, const_cast<char*>(input), const_cast<char*>(output), mode};
    return decode<uint32_t>(4, argv);
}
