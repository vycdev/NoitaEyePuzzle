/* Allocation admission for this worker on Darwin, which rejects RLIMIT_AS.
 * Charge growth between samples, so solver allocator requests cannot cross
 * the limit. Include allocated heap and physical footprint at each sample.
 */
#include <mach/mach.h>
#include <malloc/malloc.h>
#include <pthread.h>
#include <stdint.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <unistd.h>

static const uint64_t limit = 5ULL << 30;
static const uint64_t interval = 4ULL << 20;
static uint64_t observed, charged;
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static _Thread_local int checking;

static void admit(uint64_t amount) {
    if (checking || !amount) return;
    checking = 1;
    pthread_mutex_lock(&lock);
    if (!observed || charged >= interval || amount >= interval ||
        amount >= limit - observed - charged) {
        task_vm_info_data_t vm;
        mach_msg_type_number_t words = TASK_VM_INFO_COUNT;
        malloc_statistics_t heap;
        if (task_info(mach_task_self(), TASK_VM_INFO, (task_info_t)&vm, &words) != KERN_SUCCESS)
            _exit(85);
        malloc_zone_statistics(NULL, &heap);
        observed = vm.phys_footprint > heap.size_in_use ? vm.phys_footprint : heap.size_in_use;
        charged = 0;
    }
    if (observed >= limit || amount >= limit - observed - charged) _exit(86);
    charged += amount;
    pthread_mutex_unlock(&lock);
    checking = 0;
}

static uint64_t estimate(size_t size) {
    if (size >= limit) _exit(86);
    return (size + 31U) & ~31ULL;
}

static void *guard_malloc(size_t n) {
    admit(estimate(n)); return malloc(n);
}
static void *guard_calloc(size_t n, size_t size) {
    if (size && n >= limit/size) _exit(86);
    admit(estimate(n*size)); return calloc(n, size);
}
static void *guard_realloc(void *p, size_t n) {
    admit(estimate(n)); return realloc(p, n);
}
static void *guard_reallocf(void *p, size_t n) {
    admit(estimate(n)); return reallocf(p, n);
}
static void *guard_valloc(size_t n) {
    admit(estimate(n)); return valloc(n);
}
static void *guard_aligned_alloc(size_t a, size_t n) {
    admit(estimate(n)); return aligned_alloc(a, n);
}
static int guard_posix_memalign(void **p, size_t a, size_t n) {
    admit(estimate(n)); return posix_memalign(p, a, n);
}
static void *guard_zone_malloc(malloc_zone_t *z, size_t n) {
    admit(estimate(n)); return malloc_zone_malloc(z, n);
}
static void *guard_zone_calloc(malloc_zone_t *z, size_t n, size_t sz) {
    if (sz && n >= limit/sz) _exit(86);
    admit(estimate(n*sz)); return malloc_zone_calloc(z, n, sz);
}
static void *guard_zone_realloc(malloc_zone_t *z, void *p, size_t n) {
    admit(estimate(n)); return malloc_zone_realloc(z, p, n);
}
static void *guard_mmap(void *p, size_t n, int prot, int flags, int fd, off_t off) {
    if ((prot & PROT_WRITE) || (flags & MAP_ANON)) admit(estimate(n));
    return mmap(p, n, prot, flags, fd, off);
}

int lp1722_memory_limit_mib(void) { return (int)(limit >> 20); }

#define HOOK(new, old) \
    __attribute__((used, section("__DATA,__interpose"))) static const struct { \
        const void *replacement, *original; \
    } interpose_##old = {(const void *)(uintptr_t)(new), (const void *)(uintptr_t)(old)};

HOOK(guard_malloc, malloc)
HOOK(guard_calloc, calloc)
HOOK(guard_realloc, realloc)
HOOK(guard_reallocf, reallocf)
HOOK(guard_valloc, valloc)
HOOK(guard_aligned_alloc, aligned_alloc)
HOOK(guard_posix_memalign, posix_memalign)
HOOK(guard_zone_malloc, malloc_zone_malloc)
HOOK(guard_zone_calloc, malloc_zone_calloc)
HOOK(guard_zone_realloc, malloc_zone_realloc)
HOOK(guard_mmap, mmap)
