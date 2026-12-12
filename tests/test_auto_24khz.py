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
static_assert(Timing{805,1344,136}.classify() == Standard768);
static_assert(Timing{797,2047,246}.classify() == Waiting);
static_assert(Timing{749,1650,40}.classify() == Waiting);
static_assert(resolve(AutoMS9, Standard768) == StandardMS9);
static_assert(resolve(AutoMS9, Wide768) == WideMS9);
static_assert(resolve(AutoToei, Wide768) == WideToei);
static_assert(scale768(WideToei).halve && scale768(WideToei).rate == 424);
static_assert(scale768(WideMS9).halve && scale768(WideMS9).rate == 1365);
static_assert(scale768(StandardMS9).halve && scale768(StandardMS9).rate == 0);
static_assert(!scale768(StandardToei).halve && scale768(StandardToei).rate == 3768);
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
"""
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([compiler, "-std=c++17", "-Wall", "-Wextra", "-Werror",
                            "-I", str(ROOT), "-x", "c++", "-c", "-", "-o", str(Path(tmp)/"test.o")],
                           input=code, text=True, check=True)
