"""Exercise the firmware detector at compile time, including on a cross compiler."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class AutoTests(unittest.TestCase):
    def test_signal_sequences(self):
        compiler = os.environ.get("CXX") or shutil.which("c++")
        if not compiler:
            self.skipTest("Set CXX to a C++17 compiler")
        code = r"""
#include "auto_24khz.h"
using namespace Auto24k;
constexpr Timing vt3{524,2046,246}, wide{499,2047,149}, menu{448,2047,245};
static_assert(vt3.classify() == Standard);
static_assert(wide.classify() == Wide);
static_assert(Timing{499,2559,186}.classify() == Wide);
static_assert(Timing{499,2047,246}.classify() == Fallback);
static_assert(Timing{797,1856,142}.classify() == Wide768);
static_assert(Timing{797,2047,158}.classify() == Wide768);
static_assert(Timing{794,1792,112}.classify() == Wide768);
static_assert(Timing{805,1792,207}.classify() == Standard768);
static_assert(Timing{805,2303,207}.classify() == Standard768);
static_assert(Timing{805,2047,158}.classify() == Waiting);
static_assert(Timing{805,1344,136}.classify() == Standard768);
static_assert(Timing{797,2047,246}.classify() == Waiting);
static_assert(Timing{749,1650,40}.classify() == Waiting);
static_assert(resolve(AutoMS9, Standard768) == StandardMS9);
static_assert(resolve(AutoMS9, Wide768) == WideMS9);
static_assert(resolve(AutoToei, Wide768) == WideToei);
constexpr bool toeiCorrection(Source source, uint8_t preference) {
    return useToeiWide768(resolve(preference, source), source);
}
static_assert(toeiCorrection(Wide768, AutoToei) && toeiCorrection(Wide768, WideToei));
static_assert(!toeiCorrection(Wide, AutoToei) && !toeiCorrection(Wide768, AutoMS9));
static_assert(!toeiCorrection(Standard768, WideToei) && !toeiCorrection(Wide768, StandardToei));
constexpr auto wideLCD = scale768(WideToei, Wide768);
static_assert(wideLCD.halve && wideLCD.rate == 322);
static_assert(scale768(WideToei, Standard768).rate == 424);
static_assert(scale768(WideMS9, Wide768).halve && scale768(WideMS9, Wide768).rate == 1365);
static_assert(scale768(StandardMS9, Standard768).halve && scale768(StandardMS9, Standard768).rate == 26);
static_assert(scale768(StandardToei, Standard768).halve && scale768(StandardToei, Standard768).rate == 5);
static_assert(Timing{524,0,0}.classify() == Waiting);
static_assert(resolve(AutoToei, menu.classify()) == StandardToei);
static_assert(resolve(AutoToei, Wide) == WideToei);
static_assert(resolve(AutoMS9, Wide) == WideMS9);
static_assert(resolve(AutoMS9, Fallback) == StandardMS9);
static_assert(resolve(WideToei, Standard) == WideToei);
static_assert(loadPreference(-1,-1) == AutoMS9);
static_assert(loadPreference('1',-1) == AutoMS9);
static_assert(loadPreference('2',-1) == AutoToei);
static_assert(loadPreference('3',-1) == AutoToei);
static_assert(loadPreference('1','A') == WideMS9);
static_assert(loadPreference('5','A') == AutoToei);
constexpr bool transitions() {
    Detector d;
    for (int i=0; i<4; ++i) if (d.observe(vt3) != (i==3)) return false;
    if (d.observe(wide) || d.observe(wide) || d.stable.total != 524) return false;
    if (d.observe({0,0,0}) || d.stable.total != 0) return false;
    for (int i=0; i<4; ++i) if (d.observe(wide) != (i==3)) return false;
    if (d.stable.classify() != Wide) return false;
    for (int i=0; i<4; ++i) if (d.observe(menu) != (i==3)) return false;
    if (d.stable.classify() != Boot) return false;
    d.reset();
    return !d.observe(vt3) && !d.stable.total;
}
static_assert(transitions());
static_assert(Timing{797,2047,157,0x02}.classify() == Waiting);
static_assert(capture768(Wide768, false).start == 8 && capture768(Wide768, false).stop == 200);
static_assert(capture768(Wide768, true).start == 968 && capture768(Wide768, true).stop == 136);
constexpr auto xga = capture768(Standard768, false);
static_assert(xga.start == 32 && xga.stop == 232 && xga.fetch == 206);
static_assert(xga.start + 1024 - xga.stop == xga.fetch * 4);
static_assert((1448-354)*720 <= xga.fetch * 4096);
static_assert((1540-284)*636 <= xga.fetch * 4096);
constexpr bool hdSwap() {
    Detector d;
    constexpr Timing positive{797,2047,158,0x0f}, negative{797,2047,157,0x0a};
    for (int i=0; i<4; ++i) if (d.observe(positive) != (i==3)) return false;
    if (d.observe(negative) || d.stable.negativeHV()) return false;
    for (int i=0; i<4; ++i) if (d.observe(positive) != (i==3)) return false;
    for (int i=0; i<4; ++i) if (d.observe(negative) != (i==3)) return false;
    return d.stable.negativeHV();
}
static_assert(hdSwap());
"""
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([compiler, "-std=c++17", "-Wall", "-Wextra", "-Werror",
                            "-I", str(ROOT), "-x", "c++", "-c", "-", "-o", str(Path(tmp)/"test.o")],
                           input=code, text=True, check=True)
