# Changelog

## 0.5.5-beta

- Windows PTP/IP downloads start at 4 MiB per read, based on the Sony a6500 trial. The app skips calibration and falls back to 1 MiB on short replies, rejected large requests or reconnects.

## 0.5.4-experimental

- Windows PTP/IP tests 1, 2, 4 and 8 MiB reads during normal downloads. It compares three full reads per size by median throughput and prefers the smaller block within 3% of the fastest. The log shows results. Reconnects use 1 MiB.

## 0.5.3-beta

- Show live Wi-Fi download speed in MB/s and Mbit/s. Skipped files do not count toward throughput.
- Reduce memory copying and request up to 2 MiB per PTP/IP read. Reconnects use the previous 1 MiB size. Handle fragmented headers, short replies and disconnects during payload reception.

## 0.5.2-beta — 2026-11-15

- Wi-Fi (home network): a file with the camera file's name already in the folder is skipped only if it is the same size. A different photo that happens to share the name (numbering restarted after formatting, the 9999 wrap, a second camera) used to be skipped and counted as "already present"; it is now saved as `<name>-new-<n>` and the log says so. Earlier `-new-<n>` copies are checked too, so the next sync does not download them again. Files are still never overwritten.

## 0.5.1-beta — 2026-11-15

- Fixed **Stop** for Wi-Fi downloads doing nothing for a long time: the bundled `airmtp-backend.exe` runs the real backend in a child process, and only the parent was terminated, so the search went on and the app kept waiting for it. Stop now ends the whole process tree (measured: 0.2 s) and the window shows "Stopping…" right away; a stopped run is reported as "Stopped", not as an error.
- Inserting a memory card while the app is only **searching** for the camera over Wi-Fi now stops that search and opens the memory-card tab, so the card can be moved at once. A Wi-Fi download that is already copying files is never interrupted; the card button then explains that it has to finish first.

## 0.5.0-beta — 2026-11-15

- **One program, new interface.** Camera Wi-Fi Transfer and Camera Card Mover are merged into **Camera Transfer** (`Camera Transfer.exe`) with two tabs: **Over Wi-Fi** and **From memory card**. The window is drawn with HTML/CSS through Microsoft Edge WebView2: Windows 11 look, follows the light/dark theme, clearly highlighted tabs, a status card, a single main button and a folded log.
- Opens on the memory-card tab when a Sony card is in the reader, and switches to it when a card is inserted (unless a Wi-Fi download is running); a card in the reader also skips the Wi-Fi auto-start.
- Settings panel: language, notifications, Wi-Fi mode, camera IP, auto-start, Sony USB pairing, "open when a card is inserted".
- The Wi-Fi logic moved unchanged into `wifi_transfer.py`; its tests moved with it.
- Tests no longer create the default download folder in the user's Pictures folder.

## 0.4.0-beta — 2026-11-15

- New separate program **Camera Card Mover** (`Camera Card Mover.exe`): moves every photo and video off a Sony camera card in a card reader and updates the camera's own image database (`AVF_INFO`, `MEDIAPRO.XML`) the way the camera does, so the camera shows no database error afterwards. Verified on a Sony a6500.
- Refuses to touch a card unless its layout is Sony's, the database validates and the files match it; copies are verified by SHA-256 before anything is removed; the card's database is backed up first.
- Finds cards without a drive letter; optional "open when a card is inserted".
- Interface in all 12 languages.

## 0.3.9-beta — 2026-11-11

- Disabled airMTP's on-disk cache of camera file info. It maps files by MTP object handle across sessions and validates only folder timestamps; on a Sony camera, after files were deleted in the camera, a cached entry (`C0001.MP4`) led to a request the camera never answered, so every run timed out on the same file. The file list is now read from the camera each session.

## 0.3.8-beta — 2026-11-11

- While waiting for the camera to reconnect after a drop, the status line itself now says what to do on the camera (Cancel → Send to Computer), and the window is brought to the front with a beep when the connection is lost.
- If the camera does not come back within 5 minutes, the message now says it did not reconnect (not "camera not found") and lists the steps; the duplicate "Transfer did not finish" line is gone.
- An interrupted run reports how many files were saved before the drop.

## 0.3.7-beta — 2026-11-11

- Hide airMTP's start-up banner (`airmtp v…` and `Time: …, Py: …, OS: …`). It was printed again on every reconnect attempt, filling the log with one line every ~25 seconds while the app waited for the camera.

## 0.3.6-beta — 2026-11-11

- A Wi-Fi drop in the middle of a transfer no longer ends the run. The app explains (in the UI language) to press Cancel on the camera and choose Send to Computer again, then keeps reconnecting for up to 5 minutes and continues by itself; files already in the folder are not downloaded again and are counted once.
- The network read timeout is raised from 5 to 20 seconds, so short Wi-Fi stalls do not break the connection at all.
- airMTP's English "Before running airmtp again…" advice is hidden in favour of the localized message.

## 0.3.5-beta — 2026-10-05

- When the transfer starts automatically, the app keeps looking for the camera for up to 5 minutes instead of giving up after about 20 seconds. The wait is explained once in the log, the status line counts down, and Stop ends it. A manual start still fails fast.
- Added Belarusian, Ukrainian, Polish, German, French, Spanish, Italian, Portuguese, Simplified Chinese and Japanese. The language is picked from Windows automatically; the selector shows native language names.
- Translations live in `locales/`, one module per language; a test checks that every language has the same keys and placeholders as English.
- Fixed the USB pairing helper rejecting any `--language` other than Russian or English.

## 0.3.4-beta — 2026-10-05

- The transfer now starts automatically when the app opens. Controlled by the new "Start downloading when the app opens" option (on by default).
- The completion summary now checks that every file found on the camera was either downloaded or is already in the folder, and warns not to erase the card if any are missing.
- The completion dialog offers to open the download folder.
- The window title shows overall progress, so it is visible in the taskbar while minimized.
- Fixed headings rendering at body-text size: a global font option was overriding the title and section styles.
- Fixed mismatched label backgrounds inside the instruction and progress cards; aligned button heights.

## 0.3.3-beta — 2026-09-05

- Fixed a bug (PTP/IP mode) where a photo could be silently marked "already downloaded" and skipped even though it was no longer in the destination folder — for example after it was manually deleted, moved, or backed up elsewhere. The backend kept its own persistent history of every filename it had ever transferred and trusted that ledger instead of checking the destination folder, which risked photos being erased from the camera without ever actually reaching the PC.
- The duplicate check now looks only at the destination folder: a file is skipped solely when it is still physically present there. No history ledger is consulted or trusted anymore.

## 0.3.2-beta — 2026-08-21

- Fixed the MTP StorageInfo parser to read StorageDescription and VolumeLabel as separate strings.
- Shows a localized generic memory-card label when the camera does not expose its user-assigned volume name.
- Removed the camera-side selected-transfer action and its UI at user request.
- Verified the corrected storage fields live on Sony ILCE-6500.

## 0.3.1-beta — 2026-08-21

- Fixed a Windows encoding crash when a card label or filename contains Unicode characters.
- Structured backend events are now ASCII-safe JSON fields and remain backward compatible.

## 0.3.0-beta — 2026-08-21

- Replaced console-style repeated percentages with structured GUI progress events.
- Added overall file-count progress and current-file status.
- Added card capacity/free-space display when reported by the camera.
- Added optional completion notification with downloaded/skipped counts and destination.
- Added a separate camera-transfer-list action for selected files.
- Refined the main transfer card and action hierarchy.
- Documented the settings path and the deliberate no-delete safety policy.

## 0.2.0-beta — 2026-08-16

- Renamed the application to Camera Wi-Fi Transfer and removed model-specific UI text.
- Added automatic Russian/English localization and a manual language selector.
- Added broad JPEG/HEIF, RAW, and video extension support.
- Added optional manual camera IP while keeping automatic PTP/IP discovery.
- Fixed terminal Backspace progress characters appearing as squares in the GUI log.
- Preserved user-selected destination, mode, filters, and date-folder settings.
- Kept native Windows Sony USB pairing without driver replacement.
- Verified PTP/IP discovery and ARW transfer on Sony ILCE-6500.
