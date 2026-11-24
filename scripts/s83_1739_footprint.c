/* Set the XNU task footprint limit as an attribute of the solver exec. */
#include <errno.h>
#include <limits.h>
#include <spawn.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/resource.h>
#include <sys/spawn.h>

extern int posix_spawnattr_setjetsam_ext(posix_spawnattr_t *, short, int, int, int);
extern char **environ;

int main(int argc, char **argv) {
    if (argc < 4)
        return 2;
    const uint64_t mib = 1ULL << 20;
    uint64_t bytes = strtoull(argv[1], NULL, 10);
    if (bytes == 0 || bytes % mib || bytes / mib > INT_MAX)
        return 2;
    int mb = (int)(bytes / mib);
    struct rlimit core = {0, 0};
    if (setrlimit(RLIMIT_CORE, &core)) {
        perror("pre-exec setrlimit");
        return 2;
    }
    posix_spawnattr_t attr;
    int error = posix_spawnattr_init(&attr);
    if (!error)
        error = posix_spawnattr_setflags(&attr, POSIX_SPAWN_SETEXEC);
    /* XNU spawn_internal.h: fatal active and inactive task limits. */
    const short fatal_limits = 0x04 | 0x08;
    if (!error)
        error = posix_spawnattr_setjetsam_ext(&attr, fatal_limits, -1, mb, mb);
    if (!error) {
        fprintf(stderr, "RLIMIT_AS=unlimited task_footprint_limit_bytes=%llu CPU=work-count\n",
                (unsigned long long)bytes);
        error = posix_spawn(NULL, argv[2], NULL, &attr, argv + 2, environ);
    }
    errno = error;
    perror("pre-exec posix_spawn");
    return 2;
}
