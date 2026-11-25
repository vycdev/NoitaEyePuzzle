/* Set the XNU task footprint limit as an attribute of the solver exec. */
#include <errno.h>
#include <limits.h>
#include <mach/mach.h>
#include <spawn.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/resource.h>
#include <sys/spawn.h>
#include <sys/time.h>

uint64_t sh1723_footprint_limit(void) {
    task_vm_info_data_t info;
    mach_msg_type_number_t count = TASK_VM_INFO_COUNT;
    if (task_info(mach_task_self(), TASK_VM_INFO, (task_info_t)&info, &count) != KERN_SUCCESS ||
        count < TASK_VM_INFO_REV4_COUNT || info.limit_bytes_remaining == 0 ||
        UINT64_MAX - info.limit_bytes_remaining < info.phys_footprint)
        return 0;
    return info.phys_footprint + info.limit_bytes_remaining;
}

#ifndef SH1723_LIBRARY
extern int posix_spawnattr_setjetsam_ext(posix_spawnattr_t *, short, int, int, int);
extern char **environ;

int main(int argc, char **argv) {
    if (argc < 5)
        return 2;
    const uint64_t mib = 1ULL << 20;
    uint64_t bytes = strtoull(argv[1], NULL, 10);
    double seconds = strtod(argv[2], NULL);
    if (bytes == 0 || bytes % mib || bytes / mib > INT_MAX || !(seconds > 0 && seconds <= 1800))
        return 2;
    int mb = (int)(bytes / mib);
    struct rlimit cpu = {(rlim_t)seconds + 2, (rlim_t)seconds + 2};
    struct rlimit core = {0, 0};
    if (setrlimit(RLIMIT_CPU, &cpu) || setrlimit(RLIMIT_CORE, &core)) {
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
        struct itimerval profile = {{0, 0}, {(time_t)seconds, (suseconds_t)((seconds - (time_t)seconds) * 1e6)}};
        if (setitimer(ITIMER_PROF, &profile, NULL)) {
            perror("pre-exec setitimer");
            return 2;
        }
        fprintf(stderr, "RLIMIT_AS=unlimited task_footprint_limit_bytes=%llu CPU=%.6f\n",
                (unsigned long long)bytes, seconds);
        error = posix_spawn(NULL, argv[3], NULL, &attr, argv + 3, environ);
    }
    errno = error;
    perror("pre-exec posix_spawn");
    return 2;
}
#endif
