// Enlarge a compact candidate by raw equation supports, never by unchecked
// projection decisions, until all fixed slopes and single deletions pass.
#define W233_SHARED_LIBRARY
#include "shared.cpp"

constexpr int FIELD = 83;
constexpr int MENU = 82 * 82 * 82;

std::vector<int> profile_at(int ordinal) {
    int a = 1 + ordinal / (82 * 82);
    int c = 1 + ordinal / 82 % 82;
    int d = 1 + ordinal % 82;
    return {a, a * c % FIELD, c, d};
}

std::vector<OriginalArrow> subset(const ArrowForest& full, const Support& membership) {
    std::vector<OriginalArrow> rows;
    for (size_t j = 0; j < full.edges.size(); ++j) {
        if (membership[j]) rows.push_back(full.edges[j]);
    }
    return rows;
}

int main(int argc, char** argv) {
    try {
        require(argc == 2, "expected CPU limit");
        const double deadline = std::stod(argv[1]);
        int n;
        require(static_cast<bool>(std::cin >> n) && n > 0 && n < EDGE_CAP, "invalid support size");
        Support keep;
        std::vector<OriginalArrow> rows(n);
        for (int j = 0; j < n; ++j) {
            auto& e = rows[j];
            int selected;
            std::cin >> e.from >> e.to >> e.map >> e.identifier >> selected;
            require(!std::cin.fail() && (selected == 0 || selected == 1), "bad support row");
            if (selected) keep.set(j);
        }
        require(keep.any(), "empty seed support");
        const ArrowForest full(FIELD, std::move(rows));
        ArrowForest compact(FIELD, subset(full, keep));
        int additions = 0;
        long long extra_cuts = 0, parent_sums = 0, parent_dependencies = 0;
        for (int ordinal = 0; ordinal < MENU; ++ordinal) {
            if (static_cast<double>(std::clock()) / CLOCKS_PER_SEC >= deadline) {
                std::cout << "U " << ordinal << '\n';
                return 0;
            }
            const auto slopes = profile_at(ordinal);
            Shared<FIELD> trial(compact, slopes);
            Support missing, parent_missing;
            for (size_t j = 0; j < compact.edges.size(); ++j) missing.set(j);
            const bool base_proved = trial.disprove(missing);
            if (base_proved && missing.none()) continue;
            int k = 0;
            for (int j = 0; j < n; ++j) {
                if (!base_proved || (keep[j] && missing[k])) parent_missing.set(j);
                k += keep[j];
            }
            extra_cuts += static_cast<long long>(parent_missing.count());
            Shared<FIELD> backup(full, slopes);
            require(backup.disprove(parent_missing) && parent_missing.none(), "parent certificate failed");
            parent_sums += backup.sums;
            parent_dependencies += backup.zero_rows;
            const Support enlarged = keep | backup.proof_rows;
            require(enlarged != keep, "resolved a missing proof without adding a row");
            keep = enlarged;
            compact = ArrowForest(FIELD, subset(full, keep));
            ++additions;
        }
        std::cout << "P " << additions << ' ' << extra_cuts << ' ' << parent_sums << ' '
                  << parent_dependencies;
        for (const auto& arrow : compact.edges) std::cout << ' ' << arrow.identifier;
        std::cout << '\n';
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 2;
    }
}
