#pragma once
#include <stdint.h>

namespace Auto24k {
// IDs 0..3 retain the original manual API. Only the preference is persisted.
enum Profile : uint8_t {
    StandardMS9 = 0, WideMS9 = 1, WideToei = 2, StandardToei = 3,
    AutoMS9 = 4, AutoToei = 5, None = 255
};

constexpr uint8_t loadPreference(int digit, int version)
{
    if (digit < '0' || digit > '5') return AutoMS9;
    // Older builds stored the source and display together. Keep the display.
    if (version != 'A') return digit == '2' || digit == '3' || digit == '5' ? AutoToei : AutoMS9;
    return digit - '0';
}

enum Source : uint8_t { Waiting, Standard, Wide, Fallback, Boot };
struct Timing {
    uint16_t total, horizontal, pulse;

    constexpr Source classify() const
    {
        if (!horizontal || !pulse || pulse >= horizontal) return Waiting;
        // 70 Hz VGA text during Lindbergh startup. Clear any previous letterbox.
        if (total >= 447 && total <= 450) return Boot;
        if (total < 480 || total > 535) return Waiting;
        // Measured RGBHV sync signatures. The sampling clock changes with
        // PLLAD, so use pulse duration relative to the complete line.
        const uint32_t scaled = uint32_t(pulse) * 100;
        if (total >= 498 && total <= 501 &&
            scaled >= horizontal * 6UL && scaled <= horizontal * 9UL) return Wide;
        if (total >= 522 && total <= 526) return Standard;
        return Fallback;
    }
};

constexpr uint8_t resolve(uint8_t preference, Source source)
{
    if (preference <= StandardToei) return preference;
    if (source == Waiting) return None;
    if (preference == AutoToei) return source == Wide ? WideToei : StandardToei;
    return source == Wide ? WideMS9 : StandardMS9;
}

// Sample from the main loop without blocking the sync watcher or Wi-Fi.
struct Detector {
    Source candidate = Waiting;
    uint8_t count = 0;
    uint16_t candidateTotal = 0;
    Timing stable = {};
    constexpr void reset() { *this = Detector(); }
    constexpr bool observe(Timing sample)
    {
        const Source next = sample.classify();
        if (next == Waiting) {
            count = 0;
            stable = {};
            return false;
        }
        if (next != candidate || sample.total > candidateTotal + 1 ||
            candidateTotal > sample.total + 1) {
            candidate = next;
            candidateTotal = sample.total;
            count = 0;
        }
        if (count < 4) ++count;
        if (count < 4) return false;
        stable = sample;
        return true;
    }
};
} // namespace Auto24k
