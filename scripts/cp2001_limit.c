/* Keep the inherited macOS private-VM calculation and enforce a hard CPU cap. */
#define SH1723_LIBRARY
#include "sh1723_limit.c"

int main(int argc, char **argv) {
    if (argc < 5)
        return 2;
    const uint64_t unit = 64ULL << 20;
    uint64_t reserved = sh1723_reserved_vm();
    uint64_t requested = strtoull(argv[1], NULL, 10);
    unsigned long seconds = strtoul(argv[2], NULL, 10);
    if (reserved < 2 * unit || !requested || !seconds)
        return 2;

    /* Leave a margin for the new executable's shared-cache layout. */
    uint64_t offset = (reserved / unit - 1) * unit;
    struct rlimit memory = {offset + requested, offset + requested};
    struct rlimit cpu = {seconds, seconds};
    struct rlimit core = {0, 0};
    if (setrlimit(RLIMIT_AS, &memory) || setrlimit(RLIMIT_CPU, &cpu) || setrlimit(RLIMIT_CORE, &core)) {
        perror("pre-exec setrlimit");
        return 2;
    }
    fprintf(stderr, "RLIMIT_AS=%llu private_vm_budget=%llu hard_CPU=%lu\n",
            (unsigned long long)memory.rlim_cur, (unsigned long long)requested, seconds);
    struct itimerval profile = {{0, 0}, {(time_t)seconds, 0}};
    if (setitimer(ITIMER_PROF, &profile, NULL)) {
        perror("pre-exec setitimer");
        return 2;
    }
    execv(argv[3], argv + 3);
    perror("exec");
    return 2;
}
