"""Fingerprint the fixed protocol and source files before synthetic generation."""

import common as c


sources = [
    c.SCRIPTS / f"{name}.py" for name in ("common", "freeze", "generate", "select", "predict", "grade")
] + [c.W067 / f"{name}.py" for name in ("spectral_repair", "spectral", "ambiguity", "experiment")] + [
    c.ROOT / "scripts/work/W049/screen.py"
]
protocol_copy = c.datafile("main", "protocol")
with protocol_copy.open("xb") as handle:
    handle.write(c.NOTE.read_bytes())
c.save(c.receipt("main", "freeze"), {
    "utc": c.utc(), "protocol": c.record(protocol_copy),
    "sources": {str(path.relative_to(c.ROOT)): c.record(path) for path in sources},
})
