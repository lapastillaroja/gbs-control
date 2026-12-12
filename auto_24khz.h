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

enum Source : uint8_t { Waiting, Standard, Wide, Fallback, Boot, Wide768, Standard768 };
struct Timing {
    uint16_t total, horizontal, pulse;
    uint8_t sync = 0x0f; // STATUS_16: H active/high, V active/high

    constexpr bool negativeHV() const { return (sync & 0x05) == 0; }

    constexpr Source classify() const
    {
        if ((sync & 0x0a) != 0x0a || !horizontal || !pulse || pulse >= horizontal) return Waiting;
        // 70 Hz VGA text during Lindbergh startup. Clear any previous letterbox.
        if (total >= 447 && total <= 450) return Boot;
        // Counter usually reads modeline vtotal - 1. Use normalized pulse
        // width because the input PLL changes sampling rate after acquisition.
        const uint32_t scaled = uint32_t(pulse) * 100;
        if (total >= 794 && total <= 798 && scaled >= horizontal * 6UL &&
            scaled <= horizontal * 9UL) return Wide768;
        // The low and high bytes sometimes straddle 2047/2048 at lock.
        // A 207-sample XGA pulse can be paired with 1792 or 2303.
        if (total >= 805 && total <= 806 && scaled * 10 >= horizontal * 89UL &&
            scaled * 10 <= horizontal * 117UL) return Standard768;
        if (total < 480 || total > 535) return Waiting;
        if (total >= 498 && total <= 501 &&
            scaled >= horizontal * 6UL && scaled <= horizontal * 9UL) return Wide;
        if (total >= 522 && total <= 526) return Standard;
        return Fallback;
    }
};

constexpr bool is768(Source source) { return source == Wide768 || source == Standard768; }

// MADPT first halves the input when decimation is on. The fractional
// accumulator then consumes (4096 + rate) / 4096 lines per output line.
struct Scale {
    bool halve;
    uint16_t rate;
};
constexpr Scale scaleTo(uint16_t input, uint16_t lines)
{
    const bool halve = input >= 2 * lines;
    const uint16_t base = halve ? input / 2 : input;
    return {halve, uint16_t((4096UL * (base - lines) + lines / 2) / lines)};
}
constexpr bool useToeiWide768(uint8_t profile, Source source)
{
    return profile == WideToei && source == Wide768;
}

constexpr Scale scale768(uint8_t profile, Source source)
{
    // The XGA border test needs a fractional phase advance to retain
    // both single-line borders. These trims cost less than 3 lines.
    if (profile == StandardMS9) return {true, 26};
    if (profile == StandardToei) return {true, 5};
    if (useToeiWide768(profile, source)) return scaleTo(768, 356);
    return scaleTo(768, profile == WideMS9 ? 288 : 348);
}

// Capture wraps at 1024 samples. Playback fetches four samples per group.
struct Window {
    uint16_t start, stop, fetch;
};
constexpr Window capture768(Source source, bool negativeHV)
{
    const uint16_t stop = source == Standard768 ? 232 : negativeHV ? 136 : 200;
    const uint16_t fetch = source == Standard768 ? 206 : 208;
    return {uint16_t((stop + fetch * 4) % 1024), stop, fetch};
}

constexpr uint8_t resolve(uint8_t preference, Source source)
{
    if (preference <= StandardToei) return preference;
    if (source == Waiting) return None;
    if (source == Wide768) source = Wide;
    if (preference == AutoToei) return source == Wide ? WideToei : StandardToei;
    return source == Wide ? WideMS9 : StandardMS9;
}

// Sample from the main loop without blocking the sync watcher or Wi-Fi.
struct Detector {
    Source candidate = Waiting;
    uint8_t count = 0;
    uint16_t candidateTotal = 0;
    bool candidateNegative = false;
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
        if (next != candidate || (is768(next) && candidateNegative != sample.negativeHV()) ||
            sample.total > candidateTotal + 1 ||
            candidateTotal > sample.total + 1) {
            candidate = next;
            candidateNegative = sample.negativeHV();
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
