/* Launch a puzzle worker with a kernel VM ceiling and a profiling timer. */
#include <errno.h>
#include <mach/mach.h>
#include <mach/mach_vm.h>
#include <mach/vm_statistics.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/resource.h>
#include <sys/time.h>
#include <unistd.h>

uint64_t sh1723_reserved_vm(void) {
    mach_vm_address_t address = 0;
    uint64_t reserved = 0;
    for (;;) {
        natural_t depth = 0;
        mach_vm_size_t size;
        vm_region_submap_info_data_64_t info;
        mach_msg_type_number_t count = VM_REGION_SUBMAP_INFO_COUNT_64;
        kern_return_t status = mach_vm_region_recurse(mach_task_self(), &address, &size,
                                                     &depth, (void *)&info, &count);
        if (status == KERN_INVALID_ADDRESS)
            return reserved;
        if (status != KERN_SUCCESS || size == 0 || UINT64_MAX - address < size)
            return 0;
        /* Exclude inaccessible holes and read-only system shared-cache submaps. */
        if (info.max_protection == VM_PROT_NONE ||
            (info.is_submap && info.max_protection == VM_PROT_READ &&
             (info.user_tag == VM_MEMORY_SHARED_PMAP || info.user_tag == VM_MEMORY_DYLIB)))
            reserved += size;
        address += size;
    }
}

#ifndef SH1723_LIBRARY
int main(int argc, char **argv) {
    if (argc < 5)
        return 2;
    uint64_t requested = strtoull(argv[1], NULL, 10);
    double seconds = strtod(argv[2], NULL);
    uint64_t reserved = sh1723_reserved_vm();
    const uint64_t unit = 64ULL << 20;
    if (reserved < 2 * unit || requested == 0 || seconds <= 0)
        return 2;
    /* Round down by at least 64 MiB to allow for the new executable's layout. */
    uint64_t offset = (reserved / unit - 1) * unit;
    struct rlimit memory = {offset + requested, offset + requested};
    struct rlimit cpu = {(rlim_t)seconds + 2, (rlim_t)seconds + 2};
    struct rlimit core = {0, 0};
    if (setrlimit(RLIMIT_AS, &memory) || setrlimit(RLIMIT_CPU, &cpu) || setrlimit(RLIMIT_CORE, &core)) {
        perror("pre-exec setrlimit");
        return 2;
    }
    fprintf(stderr, "RLIMIT_AS=%llu reserved_offset=%llu private_vm_budget=%llu CPU=%.6f\n",
            (unsigned long long)memory.rlim_cur, (unsigned long long)offset,
            (unsigned long long)requested, seconds);
    struct itimerval profile = {{0, 0}, {(time_t)seconds, (suseconds_t)((seconds - (time_t)seconds) * 1e6)}};
    if (setitimer(ITIMER_PROF, &profile, NULL)) {
        perror("pre-exec setitimer");
        return 2;
    }
    execv(argv[3], argv + 3);
    perror("exec");
    return 2;
}
#endif
