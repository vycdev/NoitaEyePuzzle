// Appended to the frozen co2012 search by sd2065_build.py.
// Score only candidates the native search already evaluated on all nine bodies.
struct ScoutReplay {
    int prefix = 0;   // Sum of the nine independently reset strict prefix lengths.
    int covered = 0;  // Bank hits anywhere on the forced path, including after a break.
    auto operator<=>(const ScoutReplay&) const = default;
};

ScoutReplay scout_replay(const Packet& packet, const Key& key, const Trace& path) {
    Mask readers{};
    for (int site : key.readers) readers[site] = true;
    ScoutReplay result;
    const int space = key.readers[Space];
    for (int b = 0; b < Lines; ++b) {
        int age = -1;
        for (int i = packet.bounds[b]; i < packet.bounds[b + 1]; ++i) {
            const int site = path.sites[i];
            if (!readers[site] || (site == space ? age == 0 : age >= 20)) break;
            ++result.prefix;
            age = site == space ? 0 : std::max(age, 0) + 1;
        }
    }
    for (int site : key.readers) result.covered += path.counts[site];
    return result;
}
