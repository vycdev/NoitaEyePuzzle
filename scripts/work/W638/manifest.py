"""Hashes of local generated data and executables. Timings and linker IDs may vary."""
from draws import *
files='bounds.txt confirm confirm.txt dev.txt input.txt margins profile profile.txt short short.txt trails windows windows.txt'.split()
initial={name:pin(BULK/name) for name in files}
if (OUT/'bulk.json').exists():
    assert read(OUT/'bulk.json')==initial
else:
    write(OUT/'bulk.json',initial)
write(OUT/'bulk_extra.json',{name:pin(BULK/name) for name in ['retain','trails.txt']})
