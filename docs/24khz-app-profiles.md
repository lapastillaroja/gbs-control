# Automatic 24 kHz output

Select **24 kHz** on the resolution screen. The default display is the MS9.
For the Toei, enable Developer Mode in Settings and open Developer → 24 kHz settings.
Choose the display once, leave source geometry on Automatic and press **Save and apply 24 kHz**.
Manual 4:3 and 16:9 capture overrides are available in the same panel.

## Calibrated geometries

| ID | Profile | Output | Status |
|---|---|---|---|
|0|480p4:3 MS9 candidate|384 active lines, about59.69Hz|Owner confirmed successful gameplay with several NAOMI games on an MS9-29|
|1|OutRun16:9 MS9 candidate|288 content lines, about59.54Hz|MS9 unverified|
|2|16:9 Toei LCD|348 content lines from wide 480p, 356 from wide 768p at about 57.59 Hz|OutRun 2 at 800×480 and Let’s Go Jungle HD tested|
|3|480p4:3 Toei LCD|About400 scaled lines within408 visible lines, about52.20Hz|VT3 full picture and clean right edge confirmed on Toei|

Toei compensation is display-specific. It must not be used as evidence of MS9
geometry or signal compatibility. Full-screen4:3 Toei geometry at59.xxHz has
not been demonstrated without substantial cropping or repetition. Recheck 1280×768 OutRun with the new HD framing.

## Source detection

The RGBHV scaler checks sync every 100 ms and requires four consistent readings.
A vertical total of 498–501 with a sync pulse of 6–9% of the line matches the
widescreen 800×480 timing. Standard VGA normally measures 522–526. Other valid
480–535 totals use 4:3 as a fallback. VGA text at 447–450 lines uses standard
geometry with an abbreviated window on the Toei to hide stale buffer lines.
Automatic selection infers the intended presentation from measured timing.
Different content sharing a signal can require a manual override.

The lookup uses the ratio of horizontal sync width to line length because PLL
sampling changes during lock. Source changes never write flash. Each geometry
explicitly restores its capture window and memory stride, including transitions
within RGBHV mode. The 24 kHz bypass guard remains enabled.

## 768-line RGBHV inputs

Only the 24 kHz RGBHV path extends beyond the original 535-line limit.
It requires separate H/V sync and RGB output. Unknown high-resolution signals
remain subject to the 24 kHz bypass mute. The 768-line modes reuse the same
output clocks and horizontal totals as the 480p modes.

| Source | Measured vertical counter | H pulse / line | Evidence |
|---|---|---|---|
| wide768 | 794–798 | 6–9% | 1280×768 OutRun produced 797 and ~7.7%. Full letterbox confirmed on Toei. 1360×768 is a timing candidate. |
| standard768 | 805–806 | 8.9–11.7% | Lindbergh system monitor test at 805, ~10.1%, 59.818 Hz |

The counters usually read one less than the modeline total. Candidate timings
use the [Linux DRM DMT table](https://codebrowser.dev/linux/linux/drivers/gpu/drm/drm_edid.c.html#331).
These ranges are heuristics. In particular, the counters cannot distinguish
refresh variants with the same totals and sync proportions.

The input clock changes for 768 lines. MADPT optionally halves the source
height before applying the fractional rate. Wide sources target 288 content
lines on MS9 and 356 on Toei. On the Toei, wide768 uses rate 322,
display and external blanking 422/63 and playback blanking 57/59. The
three extra visible lines keep coin text clear of the bottom edge.
This calibration was confirmed on Let’s Go Jungle HD. Both sync polarities
use it. Forcing widescreen on a standard XGA input retains the earlier
348-line Toei target. Standard 768-line sources in 4:3 target roughly
384 lines on both displays.
The 4:3 monitor pattern needs a small fractional trim after halving (rate 26
on MS9, 5 on Toei) and a 206-group capture. The rightmost border can be
clipped to avoid a repeated strip. The Toei uses 390 visible output lines
for XGA. It retains the original 400-line scaling for standard 480p.

Wide 768-line signals with negative H and V sync use a capture origin 64
samples earlier than positive sync. This was measured on high-resolution
VT3 and OutRun. VT3 gameplay switched away from the 805-line system test
timing to a 797-line widescreen timing. Sync polarity is a heuristic and
does not uniquely determine the porch lengths.
The 4:3 and 16:9 overrides affect output presentation while retaining the
detected HD input sampling. Neither the widescreen CRT result nor general
support for all 768-line timings has been established.

## Settings and API

Preference byte 20 stores the choice. Byte 21 marks the new format with ASCII
A. Legacy profiles 0/1 migrate to MS9 Auto and 2/3 to Toei Auto. Missing or
invalid settings default to MS9 Auto. Manual overrides saved by this firmware
survive restarts.

- GET `/profiles/24k` reports `selected` (preference), `applied` (geometry 0–3
  or −1), `active`, `pending`, `saved`, `mode`, `component`, `source`,
  `inputVT`, `inputHT` `pulse` and `negativeHV`. The sync counters are not active pixel dimensions.
- POST `/profiles/24k` with form field `profile` selects 4 for automatic MS9,
  5 for automatic Toei, or 0–3 for fixed geometry. HTTP 202 means queued.
  Poll GET for completion. Invalid selections return 400 and a busy queue returns 409.
- The ordinary button still issues `/uc?J`. It recalls the display and override.
  Reload the page after an upgrade to replace cached controls.

Generate `profiles_24khz.h` with `python3 tools/generate_24khz_profiles.py` and
the embedded UI with `python3 tools/generate_webui.py`. See the
[build and test instructions](384p-experiment.md).
