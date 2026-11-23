// Inserted into the archived native ranker before scoring to preserve its order.
struct RowRefutations {
    int n;
    bool impossible = false;
    std::vector<std::vector<int>> diagonal;
    std::vector<std::vector<int>> singleton;
    std::vector<std::vector<std::vector<int>>> mixed;

    RowRefutations(int cards, const int* bounds, const int* arcs, int count)
        : n(cards), singleton(n, std::vector<int>(n, 0)), mixed(n * n) {
        for (int p = 0; p < count; ++p) {
            std::vector<int> pattern(arcs + bounds[p], arcs + bounds[p + 1]);
            if (pattern.empty()) {
                impossible = true;
                continue;
            }
            if (pattern.size() == 1) {
                singleton[pattern[0] / n][pattern[0] % n] = 1;
                continue;
            }
            auto anchor = std::find_if(pattern.begin(), pattern.end(), [&](int arc) {
                return arc / n != arc % n;
            });
            if (anchor == pattern.end()) diagonal.push_back(std::move(pattern));
            else mixed[*anchor].push_back(std::move(pattern));
        }
    }

    bool excludes(int size, const std::array<int, 4>& sites,
                  const std::array<int, 4>& images) const {
        if (impossible) return true;
        for (int k = 0; k < size; ++k)
            if (singleton[sites[k]][images[k]]) return true;
        // A forbidden baseline arc requires the candidate to move that site.
        for (int site : required_changes)
            if (std::find(sites.begin(), sites.begin() + size, site) == sites.begin() + size)
                return true;
        auto has_arc = [&](int arc) {
            int site = arc / n, image = arc % n;
            for (int k = 0; k < size; ++k)
                if (sites[k] == site) return images[k] == image;
            return image == site;
        };
        auto matches = [&](const std::vector<int>& pattern) {
            return std::all_of(pattern.begin(), pattern.end(), has_arc);
        };
        for (const auto& pattern : diagonal)
            if (matches(pattern)) return true;
        for (int k = 0; k < size; ++k)
            for (const auto& pattern : mixed[sites[k] * n + images[k]])
                if (matches(pattern)) return true;
        return false;
    }

    std::vector<int> required_changes;
    void finish() {
        for (int site = 0; site < n; ++site)
            if (singleton[site][site]) required_changes.push_back(site);
    }
};
