"""Apply the L1249 move law to the frozen 1896 joint menu solver."""

import sys

from ft1578_runtime import read
from jm1896_solver import command, filtered
from jm1896_solver import solve as w4_solve
from ml1870_arm import shape


def legal_domains(packet, domains):
    """Require identity, one three-cycle, or two disjoint swaps after rotation."""
    return [[row for row in options if shape(row)] for options in filtered(packet, domains)]


def solve(packet, domains, **options):
    return w4_solve(packet, legal_domains(packet, domains), **options)


if __name__ == "__main__":
    packet_path, menu_path, output, deadline, cpu = sys.argv[1:]
    packet, menus = read(packet_path), read(menu_path)
    assert legal_domains(packet, menus) == menus, "The frozen menu contains an illegal L1249 move"
    del packet, menus
    command(packet_path, menu_path, output, float(deadline), float(cpu))
