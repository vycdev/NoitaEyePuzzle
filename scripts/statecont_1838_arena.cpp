// Private allocation arena for the pinned CaDiCaL instance at a solve boundary.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <dlfcn.h>
#include <mach-o/loader.h>
#include <new>
#include <sys/mman.h>
#include <unistd.h>

namespace {
constexpr uintptr_t address = 0x600000000000ULL;
constexpr size_t capacity = 12ULL << 30;
constexpr size_t buckets = 384;
constexpr unsigned file_offset = 16384;
constexpr uint64_t magic = 0x1838CA3000000002ULL;

struct Range {
    uintptr_t begin;
    uintptr_t end;
};

struct FileHeader {
    uint64_t tag = magic;
    uint64_t used = 0;
    uint64_t heads[buckets] = {};
    uint64_t solver[2] = {};
    uintptr_t image = 0;
    Range segments[16] = {};
};

struct alignas(16) Block {
    uint64_t next;
    uint32_t requested;
    uint16_t bucket;
    uint16_t live;
};

unsigned char *arena;
FileHeader state;
bool active;
size_t page_bytes;

[[noreturn]] void fail(const char *why) {
    fprintf(stderr, "statecont arena: %s\n", why);
    abort();
}

size_t extent(size_t n) {
    if (n < 1 || n >= buckets)
        fail("invalid size class");
    if (n < 64)
        return n * 16;
    size_t bin = n - 64;
    return (1024ULL << (bin / 8)) + (128ULL << (bin / 8)) * (bin % 8);
}

size_t size_class(size_t bytes) {
    if (bytes <= 1008)
        return (std::max(bytes, size_t(1)) + 15) / 16;
    size_t lg = 63 - __builtin_clzll(bytes - 1);
    lg = std::max(size_t(10), lg);
    size_t base = 1ULL << lg;
    size_t unit = base / 8;
    size_t bin = (std::max(bytes, base) - base + unit - 1) / unit;
    return 64 + 8 * (lg - 10) + bin;
}

bool owns(const void *p) {
    uintptr_t n = reinterpret_cast<uintptr_t>(p);
    return arena && n >= address + sizeof(Block) && n - address < state.used;
}

Block *header(void *p) { return static_cast<Block *>(p) - 1; }

Range free_pages(const Block *block) {
    uintptr_t low = reinterpret_cast<uintptr_t>(block + 1);
    uintptr_t high = low + extent(block->bucket);
    return {(low + page_bytes - 1) & ~(page_bytes - 1), high & ~(page_bytes - 1)};
}

void advice(const Block *block, int mode) {
    auto [begin, end] = free_pages(block);
    if (end > begin && madvise(reinterpret_cast<void *>(begin), end - begin, mode))
        fail("cannot update free pages");
}

void *alloc(size_t bytes) {
    if (bytes > UINT32_MAX)
        fail("single allocation over 4 GiB");
    size_t bin = size_class(bytes);
    size_t size = extent(bin);
    uint64_t offset = state.heads[bin];
    Block *block;
    if (offset) {
        block = reinterpret_cast<Block *>(arena + offset);
        state.heads[bin] = block->next;
        if (block->live || block->bucket != bin)
            fail("invalid free block");
        advice(block, MADV_FREE_REUSE);
    } else {
        if (state.used + sizeof(Block) + size >= capacity)
            fail("private arena exhausted");
        block = reinterpret_cast<Block *>(arena + state.used);
        state.used += sizeof(Block) + size;
    }
    *block = {0, static_cast<uint32_t>(bytes), static_cast<uint16_t>(bin), 1};
    return block + 1;
}

void release(void *p) {
    Block *block = header(p);
    if (!block->live)
        fail("duplicate release");
    block->live = 0;
    block->next = state.heads[block->bucket];
    state.heads[block->bucket] = reinterpret_cast<unsigned char *>(block) - arena;
    advice(block, MADV_FREE_REUSABLE);
}

void *wrapped_malloc(size_t n) { return active ? alloc(n) : malloc(n); }

void wrapped_free(void *p) {
    if (owns(p))
        release(p);
    else
        free(p);
}

void *wrapped_calloc(size_t n, size_t bytes) {
    if (!active)
        return calloc(n, bytes);
    size_t total;
    if (__builtin_mul_overflow(n, bytes, &total))
        fail("allocation overflow");
    return memset(alloc(total), 0, total);
}

void *wrapped_realloc(void *p, size_t n) {
    if (!p)
        return wrapped_malloc(n);
    if (!owns(p))
        return realloc(p, n);
    if (!n) {
        release(p);
        return nullptr;
    }
    Block *block = header(p);
    if (n <= extent(block->bucket)) {
        block->requested = static_cast<uint32_t>(n);
        return p;
    }
    void *q = alloc(n);
    memcpy(q, p, block->requested);
    release(p);
    return q;
}

char *wrapped_strdup(const char *text) {
    if (!active)
        return strdup(text);
    size_t bytes = strlen(text) + 1;
    return static_cast<char *>(memcpy(alloc(bytes), text, bytes));
}

extern "C" void *cpp_new(size_t) asm("__Znwm");
extern "C" void *cpp_array(size_t) asm("__Znam");
extern "C" void cpp_delete(void *) asm("__ZdlPv");
extern "C" void cpp_delete_array(void *) asm("__ZdaPv");
extern "C" void cpp_delete_sized(void *, size_t) asm("__ZdlPvm");
extern "C" void cpp_delete_array_sized(void *, size_t) asm("__ZdaPvm");

void *new_object(size_t n) { return active ? alloc(n) : cpp_new(n); }
void *new_array(size_t n) { return active ? alloc(n) : cpp_array(n); }
void delete_object(void *p) { owns(p) ? release(p) : cpp_delete(p); }
void delete_array(void *p) { owns(p) ? release(p) : cpp_delete_array(p); }
void delete_sized(void *p, size_t n) { owns(p) ? release(p) : cpp_delete_sized(p, n); }
void delete_array_sized(void *p, size_t n) {
    owns(p) ? release(p) : cpp_delete_array_sized(p, n);
}

#define INTERPOSE(replacement, original) \
    __attribute__((used, section("__DATA,__interpose"))) \
    const void *interpose_##original[] = {reinterpret_cast<void *>(&replacement), \
                                         reinterpret_cast<void *>(&original)}

INTERPOSE(wrapped_malloc, malloc);
INTERPOSE(wrapped_free, free);
INTERPOSE(wrapped_calloc, calloc);
INTERPOSE(wrapped_realloc, realloc);
INTERPOSE(wrapped_strdup, strdup);
INTERPOSE(new_object, cpp_new);
INTERPOSE(new_array, cpp_array);
INTERPOSE(delete_object, cpp_delete);
INTERPOSE(delete_array, cpp_delete_array);
INTERPOSE(delete_sized, cpp_delete_sized);
INTERPOSE(delete_array_sized, cpp_delete_array_sized);

void locate_image(void *symbol) {
    Dl_info info;
    if (!dladdr(symbol, &info))
        fail("cannot find solver image");
    const auto *mach = static_cast<const mach_header_64 *>(info.dli_fbase);
    if (mach->magic != MH_MAGIC_64)
        fail("unexpected solver image");
    state.image = reinterpret_cast<uintptr_t>(mach);
    const auto *cursor = reinterpret_cast<const unsigned char *>(mach + 1);
    size_t slot = 0;
    for (uint32_t i = 0; i < mach->ncmds; ++i) {
        const auto *cmd = reinterpret_cast<const load_command *>(cursor);
        if (cmd->cmd == LC_SEGMENT_64) {
            const auto *seg = reinterpret_cast<const segment_command_64 *>(cmd);
            if (seg->vmsize && strcmp(seg->segname, "__PAGEZERO") &&
                strcmp(seg->segname, "__LINKEDIT")) {
                if (slot == std::size(state.segments))
                    fail("too many solver segments");
                state.segments[slot++] = {state.image + seg->vmaddr,
                                          state.image + seg->vmaddr + seg->vmsize};
            }
        }
        cursor += cmd->cmdsize;
    }
}

// Native code and constant pointers in the plugin can slide after exec.
// Heap references retain their address. The timer is detached before saving.
uint64_t rebase(const FileHeader &old) {
    uint64_t changed = 0;
    for (uint64_t i = sizeof(Block); i < state.used;) {
        auto *block = reinterpret_cast<Block *>(arena + i);
        size_t size = extent(block->bucket);
        if (i + sizeof(Block) + size > state.used || block->requested > size)
            fail("invalid block boundaries");
        if (block->live && old.image != state.image) {
            auto *words = reinterpret_cast<uintptr_t *>(block + 1);
            for (size_t j = 0; j < block->requested / sizeof(*words); ++j)
                for (const auto &segment : old.segments) {
                    if (!segment.end)
                        break;
                    if (words[j] >= segment.begin && words[j] < segment.end) {
                        words[j] = state.image + (words[j] - old.image);
                        ++changed;
                        break;
                    }
                }
        }
        i += sizeof(Block) + size;
    }
    return changed;
}

bool write_interval(FILE *file, uintptr_t first, uintptr_t last) {
    return fwrite(reinterpret_cast<const void *>(first), 1, last - first, file) == last - first;
}

bool write_arena(FILE *file) {
    uintptr_t cursor = address;
    for (uint64_t i = sizeof(Block); i < state.used;) {
        const auto *block = reinterpret_cast<Block *>(arena + i);
        if (!block->live) {
            auto [begin, end] = free_pages(block);
            if (end > begin) {
                if (!write_interval(file, cursor, begin) ||
                    fseeko(file, end - begin, SEEK_CUR))
                    return false;
                cursor = end;
            }
        }
        i += sizeof(Block) + extent(block->bucket);
    }
    return write_interval(file, cursor, address + state.used);
}
}  // namespace

extern "C" {
void statecont_arena_init(void *symbol) {
    if (arena)
        fail("arena already initialized");
    page_bytes = getpagesize();
    if (file_offset % page_bytes || sizeof(FileHeader) > file_offset)
        fail("unsupported page size");
    void *p = mmap(reinterpret_cast<void *>(address), capacity, PROT_READ | PROT_WRITE,
                   MAP_PRIVATE | MAP_ANON, -1, 0);
    if (p != reinterpret_cast<void *>(address))
        fail("preferred arena address unavailable");
    arena = static_cast<unsigned char *>(p);
    state.used = sizeof(Block);
    locate_image(symbol);
}

void statecont_arena_active(bool enable) { active = enable; }
bool statecont_arena_owns(void *p) { return owns(p); }
uint64_t statecont_arena_bytes() { return state.used; }

void statecont_arena_clear() {
    if (!arena || active)
        fail("cannot clear an active arena");
    if (mmap(arena, capacity, PROT_READ | PROT_WRITE,
             MAP_PRIVATE | MAP_ANON | MAP_FIXED, -1, 0) != arena)
        fail("cannot replace the private arena");
    state.used = sizeof(Block);
    std::fill(std::begin(state.heads), std::end(state.heads), 0);
}

bool statecont_arena_save(const char *path, uintptr_t prefix, uintptr_t full) {
    if (active || (prefix && !owns(reinterpret_cast<void *>(prefix))) ||
        (full && !owns(reinterpret_cast<void *>(full))))
        fail("invalid checkpoint boundary");
    state.solver[0] = prefix;
    state.solver[1] = full;
    FILE *file = fopen(path, "wb");
    if (!file)
        return false;
    bool ok = fwrite(&state, sizeof(state), 1, file) == 1 &&
              !fseeko(file, file_offset, SEEK_SET) && write_arena(file) &&
              !fflush(file) && !fsync(fileno(file));
    return !fclose(file) && ok;
}

int64_t statecont_arena_load(const char *path, uintptr_t *solvers) {
    if (active || state.used != sizeof(Block))
        fail("restore requires an empty arena");
    FILE *file = fopen(path, "rb");
    if (!file)
        return -1;
    FileHeader old;
    bool ok = fread(&old, sizeof(old), 1, file) == 1 &&
              old.tag == magic && old.used >= sizeof(Block) && old.used < capacity &&
              !fseeko(file, 0, SEEK_END) && ftello(file) == static_cast<off_t>(old.used + file_offset) &&
              mmap(arena, old.used, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_FIXED,
                   fileno(file), file_offset) == arena;
    if (fclose(file) || !ok)
        return -1;
    state.used = old.used;
    std::copy(std::begin(old.heads), std::end(old.heads), std::begin(state.heads));
    std::copy(std::begin(old.solver), std::end(old.solver), solvers);
    return rebase(old);
}
}
