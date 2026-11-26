// Allocation guard for this puzzle worker on Apple Silicon.
#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <limits>
#include <mach/mach.h>
#include <new>
#include <sys/mman.h>
#include <unistd.h>

namespace {
constexpr std::size_t MiB = 1024 * 1024;
constexpr std::size_t poll_allowance = 4 * MiB;
std::size_t remaining = 0;
std::size_t limit = 0;

std::size_t configured_limit() {
    if (!limit) {
        const char *setting = std::getenv("LD1828_MEMORY_BYTES");
        limit = setting ? std::strtoull(setting, nullptr, 10) : 0;
        if (limit < 16 * MiB) {
            _exit(76);
        }
    }
    return limit;
}

void admit(std::size_t bytes) {
    // Single-threaded worker. Charge a page of slack to large allocations
    // and smaller rounding overhead to the common small allocations.
    const std::size_t cap = configured_limit();
    const std::size_t charge = bytes <= 4096 ? bytes + 64 : bytes + 16384;
    if (bytes > cap || charge > cap) {
        _exit(75);
    }
    if (charge <= remaining) {
        remaining -= charge;
        return;
    }
    task_vm_info_data_t info{};
    mach_msg_type_number_t count = TASK_VM_INFO_COUNT;
    if (task_info(mach_task_self(), TASK_VM_INFO, reinterpret_cast<task_info_t>(&info), &count)
            != KERN_SUCCESS) {
        _exit(76);
    }
    // Leave a quarter of the limit for pending pages, stacks, loader and
    // allocations made internally by system libraries.
    const std::size_t watermark = cap - cap / 4;
    if (info.phys_footprint > watermark || charge > watermark - info.phys_footprint) {
        _exit(75);
    }
    remaining = std::min<std::size_t>(poll_allowance, watermark - info.phys_footprint - charge);
}

void *bounded_malloc(std::size_t bytes) {
    admit(bytes);
    return std::malloc(bytes);
}
void *bounded_calloc(std::size_t count, std::size_t bytes) {
    if (count && bytes > std::numeric_limits<std::size_t>::max() / count) {
        _exit(75);
    }
    admit(count * bytes);
    return std::calloc(count, bytes);
}
void *bounded_realloc(void *pointer, std::size_t bytes) {
    admit(bytes);
    return std::realloc(pointer, bytes);
}
void *bounded_aligned_alloc(std::size_t align, std::size_t bytes) {
    admit(bytes);
    return std::aligned_alloc(align, bytes);
}
void *bounded_valloc(std::size_t bytes) {
    admit(bytes);
    return valloc(bytes);
}
int bounded_posix_memalign(void **pointer, std::size_t align, std::size_t bytes) {
    admit(bytes);
    return posix_memalign(pointer, align, bytes);
}
void *bounded_mmap(void *address, std::size_t length, int prot, int flags, int fd, off_t offset) {
    admit(length);
    return mmap(address, length, prot, flags, fd, offset);
}
void *bounded_new(std::size_t bytes) {
    admit(bytes);
    return ::operator new(bytes);
}
void *bounded_new_array(std::size_t bytes) {
    admit(bytes);
    return ::operator new[](bytes);
}

#define INTERPOSE(replacement, original)                                             \
    __attribute__((used)) static const struct { const void *to; const void *from; }    \
        interpose_##replacement __attribute__((section("__DATA,__interpose"))) = {   \
            reinterpret_cast<const void *>(replacement), reinterpret_cast<const void *>(original)}

INTERPOSE(bounded_malloc, std::malloc);
INTERPOSE(bounded_calloc, std::calloc);
INTERPOSE(bounded_realloc, std::realloc);
INTERPOSE(bounded_aligned_alloc, std::aligned_alloc);
INTERPOSE(bounded_valloc, valloc);
INTERPOSE(bounded_posix_memalign, posix_memalign);
INTERPOSE(bounded_mmap, mmap);

// Explicit pointer casts select the throwing, unaligned C++ overloads.
__attribute__((used)) static const struct { const void *to; const void *from; }
    interpose_new __attribute__((section("__DATA,__interpose"))) = {
        reinterpret_cast<const void *>(bounded_new),
        reinterpret_cast<const void *>(static_cast<void *(*)(std::size_t)>(::operator new))};
__attribute__((used)) static const struct { const void *to; const void *from; }
    interpose_new_array __attribute__((section("__DATA,__interpose"))) = {
        reinterpret_cast<const void *>(bounded_new_array),
        reinterpret_cast<const void *>(static_cast<void *(*)(std::size_t)>(::operator new[]))};
} // namespace

extern "C" uint64_t ld1828_memory_limit() {
    return configured_limit();
}
