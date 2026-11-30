"""Route the archived macOS worker guard to the step 2128 adapter."""
from contextlib import contextmanager
from unittest.mock import patch

import eb2125_pool as frozen_pool

from bv2128_protocol import ROOT, WORK


@contextmanager
def pool(archive, stage):
    # RangeProcess asks its ROOT only for the worker script. A local class keeps
    # the frozen resource checks, timers, sample loop and cap handling intact.
    with patch.multiple(frozen_pool, WORK=WORK, WORKERS=1):
        workers = VariantPool(archive, stage)
        try:
            yield workers
        finally:
            workers.close()


class VariantPool(frozen_pool.RangePool):
    def start_workers(self, count):
        original = frozen_pool.subprocess.Popen

        def start(command, **kwargs):
            index = command.index(str(ROOT / "scripts/eb2125_worker.py"))
            command[index] = str(ROOT / "scripts/bv2128_worker.py")
            return original(command, **kwargs)

        with patch.object(frozen_pool.subprocess, "Popen", start):
            super().start_workers(count)


def packet(glyphs, pattern, variant, *, n=83, readers=27):
    return dict(n=n, reader_count=readers, ciphertext=glyphs, pattern=pattern, variant=variant)
