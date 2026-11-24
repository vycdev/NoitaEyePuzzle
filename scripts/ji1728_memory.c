/* Compare resident accounting for clean file pages and dirty private pages. */
#include <fcntl.h>
#include <mach/mach.h>
#include <stdio.h>
#include <sys/mman.h>
#include <unistd.h>

static int report(const char *stage) {
    task_vm_info_data_t info;
    mach_msg_type_number_t count = TASK_VM_INFO_COUNT;
    if (task_info(mach_task_self(), TASK_VM_INFO, (task_info_t)&info, &count) != KERN_SUCCESS)
        return 1;
    printf("%s %llu %llu %llu %llu\n", stage, info.resident_size,
           info.phys_footprint, info.external, info.internal);
    return 0;
}

int main(int argc, char **argv) {
    size_t bytes = 128u << 20;
    if (argc != 2 || report("baseline"))
        return 2;
    int fd = open(argv[1], O_RDONLY);
    if (fd < 0)
        return 2;
    volatile const unsigned char *file = mmap(NULL, bytes, PROT_READ, MAP_SHARED, fd, 0);
    volatile unsigned char *private = mmap(NULL, bytes, PROT_READ | PROT_WRITE,
                                           MAP_PRIVATE | MAP_ANON, -1, 0);
    if (file == MAP_FAILED || private == MAP_FAILED)
        return 2;
    unsigned long checksum = 0;
    size_t page = (size_t)getpagesize();
    for (size_t offset = 0; offset < bytes; offset += page)
        checksum += file[offset];
    if (checksum != 7 * (bytes / page) || report("file"))
        return 2;
    for (size_t offset = 0; offset < bytes; offset += page)
        private[offset] = 1;
    return report("file_and_private");
}
