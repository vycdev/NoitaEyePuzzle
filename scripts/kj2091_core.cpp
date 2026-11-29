// Reuse the frozen scorer and stream. Save the regeneration tally for the job.
#include "kr2090_score.cpp"

extern "C" PoolIndex* kj2091_open(const char* folder, const char* replay, const char* tally) {
    std::ofstream report(tally);
    if (!report) return nullptr;
    auto* saved = std::cout.rdbuf(report.rdbuf());
    auto* index = kr2090_open(folder, replay);
    std::cout.rdbuf(saved);
    report.close();
    if (!report) {
        kr2090_close(index);
        return nullptr;
    }
    return index;
}
