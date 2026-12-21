# YouTube Shorts Discovery & Verification Notes — Jeff Nippard (`@JeffNippard`)

Date of run: **2026-12-20**  
Channel: **Jeff Nippard** (`https://www.youtube.com/@JeffNippard`, `channel_id`: `UC68TLK0mAEzUyHx5x5k-S1Q`, `uploader_id`: `@JeffNippard`, `8,830,000` subscribers reported by `yt-dlp`)  
Reference Short already analysed: `1mGXae-LCiM` ("The Best Back Exercise No One Knows", `2025-10-07`)  
Preferred upload window: **2024-12-20 to 2026-12-20** (last 24 months)  
Format filter: vertical (`height > width`), duration `<= 180 s`, exact `channel_id`/`uploader_id` match.  
Target: **20 new top-performing Shorts** by verified `view_count` + `1mGXae-LCiM` = **21 total** in `manifest.csv`.

---

## 1. Funnel Summary

| Stage | Count | Notes |
| --- | ---: | --- |
| Seed IDs loaded (`jeff_nippard_shorts.json`) | **50** | 48 matched `@JeffNippard/shorts` page 1; 2 (`tDsbXUxpf3c`, `-MXOomtdbFg`) were not on the channel tab |
| Channel `/shorts` tab paginated (`p1`–`p4`) | **145** | Complete chronological tab (`48 + 48 + 48 + 1`, continuation token ended at `p4`) |
| Search-only IDs (not in seed or channel tab) | **70** | From 8 YouTube Shorts search queries; not on `@JeffNippard/shorts` |
| Total unique IDs discovered across all sources | **217** | `145` channel + `2` seed-only + `70` search-only |
| Candidate range in `#1`–`#79` with `approx_views >= 7,500,000` | **34** | Over 3M margin below the #20 verified cutoff (`10,628,802`) |
| Additional boundary / verification IDs fetched | **12** | Chronological probes (`#1`, `#48`, `#52`, `#56`, `#60`, `#64`, `#68`, `#72`, `#76`, `#77`, `#78`, `#80`, `#81`, `#90`), `tDsbXUxpf3c`, and `1mGXae-LCiM` (4 already in the 34 above) |
| Full `yt-dlp --dump-json` metadata fetched | **46** | `46 / 46` succeeded (`0` failures) across 3 batches (`13 + 17 + 16`) |
| Removed by `channel_id` / `uploader_id` mismatch | **1** | `tDsbXUxpf3c` (`UCB2wtYpfbCpYDc5TeTwuqFA`, not `UC68TLK0mAEzUyHx5x5k-S1Q`) |
| Removed by `height <= width` (non-vertical) | **0** | All 45 Jeff Nippard Shorts checked were vertical (`1080×1920` or `2160×3840`) |
| Removed by `duration > 180 s` | **0** | Longest checked was `161 s` (`udMD7yppV-w`); longest selected was `154.73 s` (`XUhA--3Iz2c`) |
| Removed by `upload_date < 2024-12-20` | **5** | `jy8L7l-3hRI` (`2024-12-18`), `agPLP9iZnMo` (`2024-12-14`), `E0ymPCoi2QI` (`2024-12-09`), `jf9PBwwNAMs` (`2024-12-03`), `OMgyCyT4Zc0` (`2024-10-03`) |
| Already-analysed reference Short held separately | **1** | `1mGXae-LCiM` (`2025-10-07`, refreshed `26,888,773` views; ranks **#3** overall) |
| **Qualified new Shorts in window (`>= 2024-12-20`)** | **39** | All verified on `@JeffNippard`, vertical, `<= 180 s` |
| **Selected & downloaded (new)** | **20** | All `20 / 20` downloaded & probed cleanly (`0` `older_than_window` fills needed) |
| **Total rows in `manifest.csv`** | **21** | Ranks `1–21` by verified `view_count` (`20` new + `1mGXae-LCiM`) |

### Exact Pre-Screening Notes
- All 34 Shorts in chronological positions `#1`–`#79` with `approx_views >= 7,500,000` were verified with full `yt-dlp` metadata. Positions `#80`–`#145` sit strictly before the verified `2024-12-20` boundary (see Section 3).
- Pre-screening was not used for ranking or final filtering; every selected video and `1mGXae-LCiM` was verified with full `yt-dlp` JSON metadata and `ffprobe`.
- The top unselected reserve in the window (`#21` new, `#22` overall) is `baEXLy09Ncc` ("Get NOTICEABLY BIGGER Calves With This Technique", `2025-02-13`, `10,556,818` views).

### Exact Filter Removals (from the 46 full-metadata records)
- **`channel_id` / `uploader_id` mismatch (1):**
  - `tDsbXUxpf3c` — `channel_id`: `UCB2wtYpfbCpYDc5TeTwuqFA`, `upload_date`: `2026-08-24`, `10,347,668` views, "Fake Weight Prank On Jeff Nippard!"
- **`upload_date < 2024-12-20` (5):**
  - `jy8L7l-3hRI` (tab `#78`) — `2024-12-18`, `1,932,915` views
  - `agPLP9iZnMo` (tab `#79`) — `2024-12-14`, `13,067,307` views
  - `E0ymPCoi2QI` (tab `#80`) — `2024-12-09`, `687,820` views
  - `jf9PBwwNAMs` (tab `#81`) — `2024-12-03`, `21,806,943` views
  - `OMgyCyT4Zc0` (tab `#90`) — `2024-10-03`, `3,450,244` views
- **Non-vertical (0)**
- **Duration `> 180 s` (0)**
- **Seed-only non-channel remix (excluded before metadata fetch):** `-MXOomtdbFg` (`321,000` approx views, "Jeff Nippard You asked For It || Small Dawg Remix").

---

## 2. Discovery Sources Used

No login, no cookies, no `--no-check-certificates`, and no proxy/VPN were used.

1. **Seed JSON:** `C:\Users\p001067m\AppData\Local\Temp\opencode\jeff_nippard_shorts.json` (`50` IDs; `48` overlapped page 1 of `@JeffNippard/shorts`).
2. **Channel `/shorts` tab with InnerTube browse continuation:** `https://www.youtube.com/@JeffNippard/shorts`
   - Initial `ytInitialData` HTML returned `48` Shorts (`p1`). No `"Popular"` sort chip (`chipCloudChipRenderer`) was present in the fetched HTML.
   - Following `continuationItemRenderer` tokens via `POST https://www.youtube.com/youtubei/v1/browse?key=<INNERTUBE_API_KEY>` (with `0.8–1.0 s` sleep) returned `p2` (`48`), `p3` (`48`), and `p4` (`1`, `next_cont=0`), totaling all **145** Shorts on the channel in chronological order (newest first).
3. **YouTube Search with Shorts filter (8 queries, `1.0 s` sleep between requests):**
   - `https://www.youtube.com/results?search_query=jeff+nippard&sp=EgIQCQ%3D%3D` (`25` returned, `13` new)
   - `https://www.youtube.com/results?search_query=jeff+nippard&sp=EgQIBRAJ` (`14` returned, `10` new; Shorts + This year)
   - `https://www.youtube.com/results?search_query=jeff+nippard+best+exercise&sp=EgIQCQ%3D%3D` (`25` returned, `4` new)
   - `https://www.youtube.com/results?search_query=jeff+nippard+ranked&sp=EgIQCQ%3D%3D` (`25` returned, `9` new)
   - `https://www.youtube.com/results?search_query=jeff+nippard+science&sp=EgIQCQ%3D%3D` (`25` returned, `8` new)
   - `https://www.youtube.com/results?search_query=jeff+nippard+diet+fat+loss&sp=EgIQCQ%3D%3D` (`25` returned, `12` new)
   - `https://www.youtube.com/results?search_query=jeff+nippard+workout+split&sp=EgIQCQ%3D%3D` (`25` returned, `7` new)
   - `https://www.youtube.com/results?search_query=jeff+nippard+tier+list&sp=EgIQCQ%3D%3D` (`25` returned, `7` new)
   - All `70` search-only IDs absent from `@JeffNippard/shorts` were third-party clips/reactions/re-uploads or collabs on other channels (checked via titles; `tDsbXUxpf3c` was also checked via full `yt-dlp` metadata and excluded).

---

## 3. Window Boundary Verification & Scoring

The chronological order of `@JeffNippard/shorts` was verified across the `2024-12-20` cutoff:

| Tab Index | Video ID | `upload_date` | Exact Views | Window Status |
| ---: | --- | --- | ---: | --- |
| `#70` | `baEXLy09Ncc` | `2025-02-13` | `10,556,818` | In window (top reserve) |
| `#72` | `VyOK1SUkGZs` | `2025-02-03` | `3,163,744` | In window |
| `#74` | `4KILcjhKwSU` | `2025-01-19` | `12,838,768` | In window (selected) |
| `#76` | `2FTTwnONNzU` | `2025-01-09` | `2,970,215` | In window |
| `#77` | `gEopR8_5xuQ` | `2025-01-01` | `1,261,756` | In window |
| `#78` | `jy8L7l-3hRI` | `2024-12-18` | `1,932,915` | Outside window (`< 2024-12-20`) |
| `#79` | `agPLP9iZnMo` | `2024-12-14` | `13,067,307` | Outside window (`< 2024-12-20`) |
| `#80` | `E0ymPCoi2QI` | `2024-12-09` | `687,820` | Outside window (`< 2024-12-20`) |
| `#81` | `jf9PBwwNAMs` | `2024-12-03` | `21,806,943` | Outside window (`< 2024-12-20`) |
| `#90` | `OMgyCyT4Zc0` | `2024-10-03` | `3,450,244` | Outside window (`< 2024-12-20`) |

### `manifest.csv` Metrics
- `outperformance(views/subs)` = `views / 8,830,000` (rounded to 2 decimal places).
- `score` = views rank percentile mapped to `[0, 1]`: `(21 - rank) / 20`, so rank `1` = `1.0000` and rank `21` = `0.0000`.
- `views`, `likes`, and `comments` for the 20 new downloads were read from each downloaded `.info.json` written at download time; `1mGXae-LCiM`'s existing MP4 and `.info.json` were left untouched (`2026-12-20 15:19`), while its `views` (`26,887,688` → `26,888,773`), `likes` (`708,127` → `708,141`), `outperformance`, and `score` were refreshed from the `yt-dlp --dump-json` boundary run.
- `width`, `height`, `fps`, and `duration_s` for all 21 rows were recorded from `ffprobe` on the local MP4 files.

---

## 4. Exact Commands That Worked

- **Full metadata fetch (3 batched runs via `-a`: 13 boundary/reference, 17 batch 1, 16 batch 2):**
  ```powershell
  vendor\.venvs\yt-dlp\Scripts\yt-dlp.exe `
    --compat-options no-certifi `
    --js-runtimes node `
    --skip-download --no-playlist --ignore-errors --no-warnings `
    --sleep-requests 1 --dump-json -a <batch_file.txt> | Out-File -FilePath <out.jsonl> -Encoding utf8
  ```
- **Video download (20 new Shorts batched via `-a`; `1mGXae-LCiM` excluded so existing files remained untouched):**
  ```powershell
  vendor\.venvs\yt-dlp\Scripts\yt-dlp.exe `
    --compat-options no-certifi `
    --js-runtimes node `
    --sleep-interval 2 --no-playlist --ignore-errors `
    -f "bv*[height<=1920]+ba/b" --merge-output-format mp4 --write-info-json `
    -o "C:\Users\p001067m\video-research\shorts-fitness\videos\%(id)s.%(ext)s" `
    -a "C:\Users\p001067m\AppData\Local\Temp\opencode\jn_dl20.txt"
  ```
- **Media verification probe (all 21 MP4 files):**
  ```powershell
  ffprobe -v error -show_entries stream=width,height,r_frame_rate:format=duration -of compact "<file>.mp4"
  ```

---

## 5. Problems Hit & Fixes

1. **`--flat-playlist` limitation on `/shorts`:** As documented prior to this run, `yt-dlp --flat-playlist` returns `view_count = None` and only the latest ~48 uploads. **Fix:** Used Python `urllib.request` (Windows certificate store via `ssl.create_default_context()`) to extract `ytInitialData` and follow InnerTube `browse` continuation tokens politely (`0.8–1.0 s` sleep), retrieving all **145** channel Shorts in order, then ran full `yt-dlp --dump-json` on all candidates and boundary checkpoints.
2. **PowerShell 5 parsing quirks (`&&`, nested quotes in `python -c`):** `&&` is unsupported in PowerShell 5 and double quotes inside single-quoted native arguments are stripped. **Fix:** Separated commands with `;` / newlines and piped Python scripts via here-strings (`@' ... '@ | python -`) or wrote helper scripts under `C:\Users\p001067m\AppData\Local\Temp\opencode\`.
3. **HTML `ytInitialData` brace-counter failure in `jn_order.py`:** A brace-counter-only extractor hit `JSONDecodeError` on the channel page. **Fix:** Switched to the regex extractor matching `var ytInitialData = ({.*?});</script>`, which parsed cleanly.
4. **Corporate TLS inspection & JS challenges:** Required `--compat-options no-certifi --js-runtimes node` on every `yt-dlp` invocation. Zero download or metadata errors occurred (`46/46` metadata, `20/20` downloads).
5. **Minor yt-dlp warnings during download:** `Incomplete data received in embedded initial data; re-fetching using API.` appeared during extraction; `yt-dlp` automatically re-fetched via API and merged every MP4 cleanly. No leftover `.part`, `.webm`, or unmerged files remained.
6. **4K vertical source (`W9-m9PH6NTE`):** Natively `2160×3840` on YouTube; `-f "bv*[height<=1920]+ba/b"` selected format `399+251`, delivering a clean `1080×1920` MP4 (`6.3 MB`).
7. **Seed false positive (`tDsbXUxpf3c`):** Appeared in the seed JSON and search results, but full metadata showed a different `channel_id` (`UCB2wtYpfbCpYDc5TeTwuqFA`). Excluded by the channel check.

---

## 6. Caveats & Limits

- **24-month window excludes major older hits:** Notable older Shorts such as `jf9PBwwNAMs` (`2024-12-03`, `21.8M` views) and `agPLP9iZnMo` (`2024-12-14`, `13.1M` views) — as well as high-view `p2`/`p3`/`p4` uploads like `PjBdgLNxud0` (`37M` approx), `xK6DoHBXTdw` (`36M` approx), `Z9mlsyV7Hek` (`31M` approx), and `oNJ7QvMH2Iw` (`29M` approx) — fall before `2024-12-20` and were excluded because 39 Shorts qualified inside the window.
- **Unlisted / deleted / member-only Shorts and channel-tab completeness:** Pagination ended with `next_cont=0` at `145` Shorts, which captures the public `@JeffNippard/shorts` tab as of `2026-12-20`, though unlisted, removed, or region-restricted Shorts would not appear.
- **Monotonicity assumption between `#76` and `#1`:** Positions `#1`–`#77` are assumed chronologically sorted (`#77` = `2025-01-01`, `#78` = `2024-12-18`), and only items with `approx_views >= 7.5M` inside `#1`–`#79` were fetched in full; no item below `7.5M` approx views could plausibly exceed `10.63M` exact views given YouTube's rounding.
- **Live view & subscriber drift:** `view_count` ticked up by small amounts between metadata fetch and download (e.g. `3Xiua0NMjSU`: `76,853,561` → `76,853,571`). `channel_follower_count` is rounded by YouTube (`8,830,000` on all 21 records). `comment_count` is also rounded by YouTube (e.g. `3000`, `10000`).
- **Frame rate metadata (`29.97` vs `30.0` fps):** `yt-dlp` reports `30`/`30.0` fps for all 21 videos, whereas `ffprobe` reports `r_frame_rate=30000/1001` (`29.97` fps) for `2cP7f8kBBpk` and `W9-m9PH6NTE`, and `30/1` (`30.0` fps) for the other 19.
- **Pre-existing `1mGXae-LCiM` timestamp:** The pre-existing `1mGXae-LCiM.mp4` and `.info.json` files were left untouched; refreshed view/like counts came from `yt-dlp --dump-json` run during this session.
- **Extended-length Shorts:** Two selected Shorts exceed 90 s (`XUhA--3Iz2c`: `154.73 s`; `dKuEOFTEvd8`: `143.79 s`), and two others exceed 60 s (`4KILcjhKwSU`: `88.21 s`; `qOe5uDVSqnE`: `80.77 s`); all satisfy the `<= 180 s` rule.
