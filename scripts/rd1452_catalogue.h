// Exact sparse action support when reader coordinates are puzzle variables.
#pragma once

struct ReaderCatalogue {
    int n;
    vector<SparseRow> rows;
    array<vector<int>, 32> moving;
    array<array<vector<int>, 32>, 32> target;
    array<Mask, 32> next{};

    explicit ReaderCatalogue(int size) : n(size) {
        for (int r = 0; r < n; ++r) next[r] = Mask(1) << ((r+1)%n);
        add({});
        for (int u = 0; u < n; ++u) for (int v = u+1; v < n; ++v)
            for (int w = v+1; w < n; ++w) {
                add({{u,v},{v,w},{w,u}});
                add({{u,w},{w,v},{v,u}});
                for (int z = w+1; z < n; ++z) {
                    add({{u,v},{v,u},{w,z},{z,w}});
                    add({{u,w},{w,u},{v,z},{z,v}});
                    add({{u,z},{z,u},{v,w},{w,v}});
                }
            }
    }

    void add(initializer_list<pair<int,int>> changes) {
        SparseRow row;
        const int index = int(rows.size());
        for (auto [r, y] : changes) {
            row.moved |= Mask(1) << r;
            row.cells[row.changes] = r;
            row.targets[row.changes++] = next[y];
            moving[r].push_back(index);
            target[r][bit(next[y])].push_back(index);
        }
        rows.push_back(row);
    }

    bool fits(const SparseRow& row, const Mask* domains, Mask required,
              Mask reader_options, Mask hole_options) const {
        if (required & ~row.moved) return false;
        for (int k = 0; k < row.changes; ++k)
            if (!(domains[row.cells[k]] & row.targets[k])) return false;
        // A legal row maps a hole to the emitted reader in the shifted-pull
        // convention. Until all readers are bound this is a local support test.
        Mask unchanged_holes = hole_options & ~row.moved;
        if ((((unchanged_holes << 1) | (unchanged_holes >> (n-1))) & reader_options))
            return true;
        for (int k = 0; k < row.changes; ++k) {
            const Mask source = Mask(1) << row.cells[k];
            if ((hole_options & source) && (reader_options & row.targets[k] & ~source))
                return true;
        }
        return false;
    }

    Mask forced(const Mask* domains) const {
        Mask required = 0;
        for (int r = 0; r < n; ++r)
            if (!(domains[r] & next[r])) required |= Mask(1) << r;
        return required;
    }

    bool supported(const Mask* domains, Mask reader_options, Mask hole_options,
                   Mask* unions) const {
        Mask required = forced(domains);
        auto valid = [&](int i) { return fits(rows[i], domains, required, reader_options, hole_options); };
        if (required) {
            Mask always_moved = (Mask(1) << n)-1;
            bool any = false;
            for (int i : moving[bit(required)]) {
                if (!valid(i)) continue;
                const SparseRow& row = rows[i];
                any = true;
                always_moved &= row.moved;
                for (int k = 0; k < row.changes; ++k) unions[row.cells[k]] |= row.targets[k];
            }
            if (!any) return false;
            for (int r = 0; r < n; ++r)
                if (!(always_moved & (Mask(1) << r))) unions[r] |= next[r];
            return true;
        }
        // With few fixed cells, index by the requested moved target. The
        // identity, when legal, supplies every baseline value immediately.
        Mask missing_baseline = (Mask(1) << n)-1;
        auto include = [&](const SparseRow& row) {
            for (Mask supported = missing_baseline & ~row.moved; supported; supported &= supported-1)
                unions[bit(supported)] |= next[bit(supported)];
            missing_baseline &= row.moved;
            for (int k = 0; k < row.changes; ++k) unions[row.cells[k]] |= row.targets[k];
        };
        if (valid(0)) include(rows[0]);
        for (int r = 0; r < n; ++r) {
            for (Mask options = domains[r] & ~next[r]; options; options &= options-1) {
                const int y = bit(options);
                if (unions[r] & (Mask(1) << y)) continue;
                const auto& list = target[r][y];
                auto it = find_if(list.begin(), list.end(), valid);
                if (it != list.end()) include(rows[*it]);
            }
            if (!(unions[r] & next[r])) {
                for (size_t i = 1; i < rows.size(); ++i) {
                    if (!(rows[i].moved & (Mask(1) << r)) && valid(int(i))) {
                        include(rows[i]);
                        break;
                    }
                }
            }
            if (!unions[r]) return false;
        }
        return true;
    }

    const SparseRow* canonical(const Mask* domains, Mask reader_options, Mask hole_options) const {
        Mask required = forced(domains);
        for (const auto& row : rows)
            if (fits(row, domains, required, reader_options, hole_options)) return &row;
        return nullptr;
    }
};
