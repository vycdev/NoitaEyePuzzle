"""Build the replay observer from the pinned, untouched deck-hole reader copy."""
from pathlib import Path
import subprocess

from dh2050_build import FLAGS

HERE = Path(__file__).resolve().parent


def build_probe(build):
    source = build / "dh2050_v1.cpp"
    text = source.read_text()
    points = {
        "class Search {": '#include "ec2055_probe.hpp"\n\nclass Search {',
        'else if (covered.present) print("coverage", covered);':
            'else if (covered.present) print("coverage", covered);\n'
            '        ec2055::rank(packet, initial, by_size, cpu_start + budget + 20, awake_deadline);',
    }
    for old, new in points.items():
        assert text.count(old) == 1
        text = text.replace(old, new)
    observed = build / "ec2055_probe.cpp"
    observed.write_text(text)
    binary = build / "ec2055-probe"
    subprocess.run([*FLAGS, str(observed), "-o", str(binary)], check=True, timeout=60)
    return observed, binary
