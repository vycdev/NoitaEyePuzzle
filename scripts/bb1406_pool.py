"""Run one frozen 1388 pool worker with BANKBUILD2 paths."""
import sys

from bb1406_run import G, R, RB, port
import bp1400_build as inherited


if __name__ == "__main__":
    tag, index, seed = sys.argv[1:]
    inherited.G = port.G = G
    inherited.R = port.R = R
    inherited.pool_worker(tag, int(index), int(seed), RB)
