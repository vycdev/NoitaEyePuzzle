"""Instrument the frozen trace engine to identify static routes and lived failures."""

import subprocess

from cd1917_intake import ROOT, pin, read
from dw1923_run import verified
from js1932_run import BUILD, PARENT, WORK, deadline_for
from cd1917_intake import awake

SOURCE = WORK / "trace1932.cpp"
BINARY = WORK / "trace1932"


def build():
    """Keep the diagnostic changes distinct from the frozen search strategy."""
    source = verified(read(PARENT / "FREEZE.json")["source"]).read_text()
    changes = (
        ("size_t id;\n};", "size_t id;\n    int body, end;\n};"),
        ("std::set<std::vector<int>>& unique_touches) {\n        if (actions.empty())",
         "std::set<std::vector<int>>& unique_touches, int body, int end) {\n        if (actions.empty())"),
        ("glyph, 0, routes.size()});", "glyph, 0, routes.size(), body, end});"),
        ("r.glyph, 0, unique_touches);", "r.glyph, 0, unique_touches, r.body, r.clock);"),
        ("target, -1, end.clock, unique_touches);", "target, -1, end.clock, unique_touches, r.body, r.clock);"),
        ("        build_cpu = cpu() - cpu_start;", """        if (n == 83) {
            for (size_t i = 0; i < routes.size(); ++i) {
                const auto& route = routes[i];
                std::cout << "route " << i << ' ' << route.id << ' ' << route.body << ' ' << route.end
                          << ' ' << route.start << ' ' << route.target << ' ' << route.reset_glyph << ' ';
                array_json(std::cout, route.actions);
                std::cout << ' ';
                write_mask(std::cout, route.reachable.front());
                std::cout << '\\n';
            }
        }
        build_cpu = cpu() - cpu_start;"""),
        ("        if (point.cell == -2) {\n            explain_route",
         """        if (point.cell == -2) {
            trace_conflict(index, point);
            explain_route"""),
        ("        return bind_reset(point.pos, route.reset_glyph, proof);", """        const bool consistent = bind_reset(point.pos, route.reset_glyph, proof);
        if (!consistent) trace_conflict(index, point);
        return consistent;"""),
        ("    bool update_watches(int cell, Reasons& conflict) {", """    void trace_conflict(int index, WatchPoint point) {
        if (n != 83 || index != 343 || reported_conflicts >= 12) return;
        ++reported_conflicts;
        const auto& route = routes[index];
        std::cout << "failure " << index << ' ' << point.clock << ' ' << point.pos
                  << ' ' << point.cell << ' ';
        int p = route.target;
        for (int i = int(route.actions.size()) - 1; i > point.clock; --i) {
            const int x = route.actions[i], q = rows[x].source(p);
            assert(q >= 0);
            std::cout << i << ':' << x << ':' << p << ':' << q << ' ';
            p = forward(q);
        }
        if (point.clock >= 0) {
            const int x = route.actions[point.clock], q = rows[x].source(p);
            assert(q >= 0);
            std::cout << point.clock << ':' << x << ':' << p << ':' << q;
        }
        std::cout << '\\n';
    }

    int reported_conflicts = 0;

    bool update_watches(int cell, Reasons& conflict) {"""),
    )
    for old, new in changes:
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    SOURCE.write_text(source)
    subprocess.run([*BUILD, str(SOURCE), "-o", str(BINARY)], check=True,
                   timeout=deadline_for(1)-awake())
    return pin(SOURCE), pin(BINARY)


if __name__ == "__main__":
    print(build())
