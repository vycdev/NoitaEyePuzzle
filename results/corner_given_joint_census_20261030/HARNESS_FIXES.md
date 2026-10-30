# Harness fixes

1. Initial invocation stopped at Python parsing: a closing parenthesis was missing in the map validation assertion. Added it and reran the complete fixtures from the beginning; no census had started.

2. Fixture loop shadowed the output-directory variable with the D gate boolean, causing a TypeError at fixture serialization. Renamed the local gate variable and reran the complete fixture suite; no census had started.
