# Tesseract (premium 3D, optional)

Findings: `docs/research/mg-tools/tesseract.md`. Tesseract is free under US$1M annual revenue; telemetry is on by default.

- **Install (Windows, user level):** extract the release zip, run `powershell -ExecutionPolicy Bypass -File .\<release>\install.ps1`; it installs `%LOCALAPPDATA%\Tesseract\bin\tsrct.cmd`. Check with `tsrct --version`.
- **Telemetry:** `tsrct telemetry status`; `tsrct telemetry disable` turns it off. That is the user's call; ask first.
- **Build** scenes as action batches with `tsrct project apply`; get field names from `tsrct project schema NAME`.
- **Person in front of a graphic:** Tesseract's own `personMatte` and the path-tracer denoiser need a download that the corporate network blocks. Use a matte made by `matte.py`/rembg (see [rotoscoping.md](rotoscoping.md)), imported as a video and applied with `setFxLayerTrackMatte mode:"luma"` on a copy of the footage.
- **Path tracer:** `tsrct export --renderer path-tracer --samples 64 --no-denoise` costs about 3 s per frame (a 3 s clip took ~4.6 min). Raster is fast but flat. Plan the render time before promising it.
- **Transparent overlay:** `tsrct export --format prores --fx-solo main:<layerOrGroupId>` gives ProRes 4444 with alpha; composite it with ffmpeg. Full composite: `tsrct export` gives H.264/AAC MP4 (`--resolution`, `--fps`).
- Arabic text works in 2D and 3D. Colours stay TOB tokens.
- Untested: HDR footage, `tsrct track`.
