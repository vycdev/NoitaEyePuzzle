"""Build retained physical packets and independently replay the joint R chart."""
from screen import IDS, P, PAIRS, Case, arrow_menu, cpu_seconds, read_eye, save, support_controls
from word_proofs import word_certificates


def retained_case(name, rows, physical, ids, added, slopes=()):
    retained, all_singletons = arrow_menu(rows, ids)
    assert set(added) <= set(all_singletons)
    for _, passage, arrow in added:
        retained[passage].add(tuple(arrow))
    primary = tuple(tuple(dict.fromkeys(a for a in rows[i] if a in retained[i])) for i in ids)
    positioned = {i: tuple((offset, a) for offset, a in enumerate(physical[i]) if a in retained[i])
                  for i in ids}
    replay = tuple(tuple(a for _, a in positioned[i]) for i in ids)
    return Case(name, primary, replay, slopes=slopes), positioned


def complete_chart(witness, labels):
    partial = witness["chart"]
    unused_labels = sorted(set(labels) - partial.keys())
    unused_coords = sorted(set(range(P)) - set(partial.values()))
    chart = {**partial, **dict(zip(unused_labels, unused_coords))}
    assert len(chart) == P and set(chart.values()) == set(range(P))
    return chart


def audit_positive_word_controls(chart, rows):
    checked = 0
    for _, packet, truth, _ in support_controls(chart, rows):
        if not truth:
            continue
        for ids in PAIRS:
            _, all_singletons = arrow_menu(packet, ids)
            _, physical = retained_case("word_positive", packet, packet, ids, all_singletons)
            found, _ = word_certificates(physical)
            assert "AGL" not in found
            if all(pow(truth[passage][0], 41, P) == 1 for passage in ids):
                assert "QR" not in found
            checked += 1
    return checked



def main():
    before = cpu_seconds()
    chart, rows, physical, _ = read_eye()
    case, registered = retained_case("joint_repeat_independent", rows, physical, IDS, ())
    naming = {21: 0, 25: 1, 26: 81, 34: 6, 40: 2, 48: 8, 57: 5, 60: 78,
              66: 80, 67: 4, 81: 7}
    witness = case.replay({"chart": naming, "slopes": (1, 1, 1, 1)})
    assert witness["intercepts"] == [2, 6, 4, 1]
    extended = complete_chart(witness, chart)
    save("joint_repeat_witness", {"partial": witness, "full_chart": extended,
                                  "registered_rows": registered, "time_cpu_seconds": cpu_seconds() - before})


if __name__ == "__main__":
    main()
