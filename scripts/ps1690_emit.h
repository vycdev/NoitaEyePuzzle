// Send bounded batches from the pinned W4 traversals to the exact text index.
#include <cstddef>
#include <cstdint>
#include <vector>

using ReadingCallback = int (*)(const std::uint8_t*, std::size_t);

class ReadingSink {
    ReadingCallback callback;
    std::vector<std::uint8_t> buffer;
    const std::size_t chunk;

public:
    ReadingSink(ReadingCallback cb, std::size_t record_size)
        : callback(cb), chunk(2048 * record_size) {
        buffer.reserve(chunk);
    }

    int flush() {
        if (buffer.empty()) return 0;
        const int status = callback(buffer.data(), buffer.size());
        buffer.clear();
        return status;
    }

    int push(const std::uint8_t* witnesses, std::size_t width, const std::string& text) {
        buffer.insert(buffer.end(), witnesses, witnesses + width);
        buffer.insert(buffer.end(), text.begin(), text.end());
        return buffer.size() >= chunk ? flush() : 0;
    }
};
