"""Early-order controls for the same eight literal W164 settings."""

from collections import Counter
import random
import resource
import time

from literal import SEED, compare, eye_inputs, matched_packets, no_doubles, score, write_result

COUNT = 99


def relabeled_packets(bodies, raw, chart):
    rng = random.Random(SEED)
    fixed = {66} | {panel[0] for panel in raw}
    free = [glyph for glyph in chart if glyph not in fixed]
    for number in range(1, COUNT + 1):
        shuffled = free.copy()
        rng.shuffle(shuffled)
        mapping = {**{glyph: glyph for glyph in fixed}, **dict(zip(free, shuffled))}
        inverse = {new: old for old, new in mapping.items()}
        assert set(inverse) == set(chart)
        packet = tuple(tuple(mapping[glyph] for glyph in body) for body in bodies)
        for original, changed, panel in zip(bodies, packet, raw):
            transformed = (panel[0],) + changed
            assert tuple(inverse[glyph] for glyph in transformed) == panel
            assert Counter(changed) == Counter({mapping[glyph]: n
                                                for glyph, n in Counter(original).items()})
            assert changed[0] == 66 and no_doubles(changed)
        yield {'draw': number, 'mapping': shuffled, 'moved_labels': sum(a != b for a, b in zip(free, shuffled))}, packet


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (180, 180))
    began = time.perf_counter()
    bodies, raw, chart, geometry = eye_inputs()
    eyes = score(bodies, raw, chart, geometry=geometry)
    groups = {
        'fixed_66_labeled_histograms': matched_packets(bodies, starts=1, count=COUNT),
        'common_relabel_full_equality_pattern': relabeled_packets(bodies, raw, chart),
    }
    for name, group in groups.items():
        controls = []
        for record, packet in group:
            targets = [(data[0],) + body for data, body in zip(raw, packet)]
            record['scores'] = score(packet, targets, chart)
            controls.append(record)
        comparison = compare(eyes, controls)
        maxima = [max(row['total_prefix'] for row in control['scores']) for control in controls]
        write_result(name + '.json', {
            'seed': SEED, 'panel_count': len(bodies), 'controls': controls,
            'comparison': comparison, 'control_menu_maximum_range': (min(maxima), max(maxima)),
        })
        print(name, comparison['menu_maximum'], min(maxima), max(maxima), flush=True)
    print('Wall seconds:', time.perf_counter() - began)


if __name__ == '__main__':
    main()
