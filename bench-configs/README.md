# Firmware profile inputs

Automatic selection uses these four calibrated geometries. These JSON files generate `profiles_24khz.h`; keep them with the firmware so
normal and diagnostic builds are reproducible. See
[profile IDs and behavior](../docs/24khz-app-profiles.md).

- `standard-rgbhv-384p-candidate.json`:4:3 MS9 candidate, about59.69Hz.
- `outrun-ms9-384p-candidate.json`:16:9 MS9 candidate, about59.54Hz.
- `outrun-toei-426-candidate.json`:16:9 Toei, about57.59Hz.
- `vt3-toei-52hz-candidate.json`:4:3 Toei, about52.20Hz, full-picture scaling with proportional width reduction.

The owner tested the 4:3 profile successfully with several NAOMI games on an MS9-29. The OutRun 16:9 profile still needs CRT testing.

For 768-line sources the firmware applies additional capture, stride,
scaling and blanking adjustments in `process24kProfile()` using
`auto_24khz.h`. Replaying a base JSON alone replaces those adjustments.

Use `python3 tools/generate_24khz_profiles.py` after changing these files.
`tools/gbs_config.py --apply FILE --output RECEIPT` can replay one on an
already-running compatible bench build. It saves a before snapshot and undo
transaction first. Whole snapshots include status/reset fields and must not
be replayed indiscriminately.

Experimental-only configurations and hardware workflows live in the private
[gbs-bench repository](https://github.com/lapastillaroja/gbs-bench).
