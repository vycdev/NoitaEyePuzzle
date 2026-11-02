# Engineering log

Before stage1: `python` was absent from the shell PATH; use the supplied venv's
absolute Python3.12 path. A syntax typo (`else24`) was fixed before execution.
Stage1's diagnostic enumeration of one-character literal runs exceeded a fixed
6,000-run buffer; replaced the helper's fixed buffer with bounded doubling to
96,000, without changing algorithms or predicates. The failed partial attempt
is conservatively charged60 numerical seconds and has no validation credit.
An explicit py_compile cache was moved into this task's ignored generated/.
No saved input, historical script, seed namespace or historical receipt changed.

Final cache audit: CPython cached the first imported local modules before the runtime module could disable bytecode. The two caches are preserved under generated/import_startup_cache/. Entry scripts now disable bytecode before importing local modules; every scientific function/class AST is unchanged, and the frozen engine/transport hashes remain unchanged. No scientific result was rerun or regraded.
