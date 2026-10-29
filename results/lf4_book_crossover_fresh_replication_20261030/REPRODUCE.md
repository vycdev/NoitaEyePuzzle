Run the arithmetic-only audit from repository root:

    PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/lf4_book_crossover_fresh_replication_20261030/audit.py

This regenerates AUDIT.json; it does not reproduce a physical pipeline, a pilot, or a main study. The copied factory and guard are incomplete diagnostic artifacts. The fixture output is ignored bulk, with a hash recorded in GENERATED_MANIFEST.json.

To regenerate only the diagnostic synthetic factory fixture in this clone (not a validated packet):

    NODE_OPTIONS='--require ./results/lf4_book_crossover_fresh_replication_20261030/guard.cjs' EDIT_NAMESPACE=357000000 NOITA_DATA_ROOT="$PWD" UV_THREADPOOL_SIZE=1 node --single-threaded --v8-pool-size=1 results/lf4_book_crossover_fresh_replication_20261030/factory.cjs 357000000 0 > results/lf4_book_crossover_fresh_replication_20261030/generated/factory_fixture.json

A second execution produced byte-identical factory output. This does not validate the scientific read guard or the experiment.
