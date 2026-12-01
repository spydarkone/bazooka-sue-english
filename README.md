# Bazooka Sue — English translation

Unofficial English translation of the German DOS adventure **Bazooka Sue**
(1996, Black Box Engine). Only text and subtitles are translated — the German
voice recordings, music and videos are untouched.

**Status: complete.** All 7,530 translatable text occurrences across the 112
script blocks are in English (3,579 unique lines, 97.8% of all unique strings;
the remaining 79 are asset ids, debug placeholders, punctuation and CP437
symbols). The patched `CODE` is the same size as the original, every modified
block carries a valid CRC, and the build has been played through in DOSBox-X.

---

## What is translated

* Dialogue, subtitles, item descriptions, examine text, and other prose stored
  in the game's script archive (`CODE`).
* **Not translated:** recorded voice (stays German), music, videos, and text
  drawn into background graphics (shop signs such as `HOTEL` or `Figaro`).
  That artwork is not stored in `CODE`.
* `build/remaining.txt` lists the 79 non-prose strings left unchanged.

## Play it

You need your own copy of Bazooka Sue and its CD (the large `DAT`, `WAV` and
`FLC` assets are streamed from it). The translation itself is a single file,
`CODE`, the game's script archive.

### Option A — use the ready-made `CODE` (easiest)

1. Download [`CODE`](CODE) from this repository (1,528,241 bytes).
2. Close the game completely — the engine reads `CODE` only at startup.
3. In your game folder, back up the original:
   rename `CODE` to `CODE.orig` (or copy it somewhere safe).
4. Copy the downloaded `CODE` into that folder, replacing the old one.
5. Check `SUE.CFG` in the same folder. It must point at that file, normally:

   ```
   CODE=C:\CODE
   ```

   The `C:\...` paths are relative to the folder you mount as `C:` in DOSBox,
   not to your real Windows drive.
6. Start the game. The subtitles should be English.

### Option B — apply the binary patch

If you prefer a small download, or want to be sure the patch matches your exact
original file, use `patch/CODE.patch` (65 KB) instead:

```bash
python tools/apply_patch.py /path/to/original/CODE patch/CODE.patch CODE
```

Windows example:

```bat
python tools\apply_patch.py CODE.orig patch\CODE.patch CODE
```

The tool verifies that the input is the original German script (size and
SHA-256), applies the differences, verifies the result, and writes a new
`CODE`. Your original file is never modified. Then install the output as
described above.

## Verify

The patched file must be **exactly 1,528,241 bytes** and named `CODE`.

```
SHA-256 (patched)  b847d229a74cea1733b5964039b4a021968d5d5460c4072414c25dc9bc418c12
SHA-256 (original) b2955ba2ccef63f8d1522a83e8add6debbee231c72fb678afe00f41922f87a33
```

On Windows:

```powershell
Get-FileHash .\CODE -Algorithm SHA256
certutil -hashfile CODE SHA256
```

## Running it in DOSBox-X

Example `[autoexec]` section (adjust the Windows paths; the game folder becomes
`C:`, the CD becomes `E:`):

```
[autoexec]
mount c "C:\BAZOOKA"
mount e "D:\" -t cdrom
c:
demo.exe
```

* `mount c` must point at the folder containing `DEMO.EXE` and `CODE`.
* `mount e` must point at your CD and contain `DAT`, `WAV` and `FLC`.
  Mounting the CD as `E:` keeps the default `SUE.CFG` working.
* Suggested DOSBox-X settings: `memsize=32`, `machine=svga_s3`,
  Sound Blaster `A220 I7 D1 H5`.
* On first start the game asks for a music card: press **A** (Sound Blaster).
  The choice is saved in `PATCH\JVSOUND.CFG`.

Fresh-install notes:

1. Create a writable folder (for example `C:\BAZOOKA`).
2. Run the CD's `INSTALL.EXE`, or copy `DEMO.EXE`, `DOS4GW.EXE`,
   `ULTRAMID.EXE`, `ULTRAMID.INI` and the `INV`, `PATCH`, `MIDI` folders there.
   (`DEMO.EXE` is the full game's executable; that is its real name.)
3. Copy `CODE` into the same folder and create/keep this `SUE.CFG`:

   ```
   CDROM=E:
   SAVE=C:\
   INV=C:\INV\
   PATCH=C:\PATCH\
   MIDI=C:\MIDI\
   WAV=E:\WAV\
   FLC=E:\FLC\
   DAT=E:\DAT
   CODE=C:\CODE
   ```

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `Checksummen-Fehler in Script ...` | `CODE` is corrupt or truncated. Re-copy it; do not edit it. |
| Still German | The engine reads `CODE` only at startup: close DOSBox-X fully and relaunch. Confirm `CODE=` in `SUE.CFG` points at the replaced file. |
| `Cannot load music (...)` / `Kann Dummy midi file nicht laden` | MIDI files are read-only. Clear the flag on the whole folder: `Get-ChildItem -Recurse -File \| % { $_.IsReadOnly = $false }`. |
| Black screen / "insert CD" after the intro | The CD is not mounted at the drive named in `SUE.CFG` (`CDROM=`), or `DAT`/`WAV`/`FLC` are missing. |
| Runs too fast or too slow | Adjust DOSBox-X cycles (`cycles=auto` or e.g. `cycles=20000`). |
| No sound at all | Start with `demo.exe -n`, or re-run `demo.exe -fa` to reconfigure. |
| Patch says it does not match | You supplied a modified or different release of `CODE`; use the untouched original from the CD. |

## Repository layout

| Path | Contents |
|---|---|
| `CODE` | The finished English script archive — install this. |
| `patch/CODE.patch` | Binary patch (original → translated), 65 KB. |
| `build/master.tsv` | The full translation table, 3,579 `de<TAB>en` entries. |
| `build/tr_*.tsv`, `build/town1.tsv` | Translation batches, one per game region. |
| `build/overrides.tsv` | Shortened rewrites for lines that overflow their slot. |
| `build/remaining.txt` | The 79 non-prose strings intentionally left in German. |
| `tools/patch_code.py` | Parses `CODE`, replaces strings in place, pads to the original length, recomputes CRCs. |
| `tools/merge_master.py` | Merges the batches into `master.tsv` and reports coverage. |
| `tools/verify.py` | Post-build check: block count, CRCs, file size, untranslated keys. |
| `tools/make_patch.py` / `tools/apply_patch.py` | Create / apply the binary patch. |
| `tools/add_ku_hu.py` | Regenerates the KÜCHE/HÜTTE batch (`build/tr_18.tsv`). |
| `tools/extract_strings.py` | Dumps every string of a `CODE` to TSV. |
| `tools/dump_script.py` | Per-block dump with slot sizes (useful when a line is too wide). |

## Rebuilding from source

Requirements: Python 3.8+ and your own **original German `CODE`** (not included
in this repository). Put it at `build/CODE.orig`.

```bash
# regenerate the KÜCHE/HÜTTE batch (only needed if you edit add_ku_hu.py)
python tools/add_ku_hu.py

# merge all batches into build/master.tsv and report coverage
cd build
python ../tools/merge_master.py CODE.orig
cd ..

# patch, verify, and regenerate the binary patch
python tools/patch_code.py build/CODE.orig CODE build/master.tsv
python tools/verify.py CODE build/CODE.orig
python tools/make_patch.py build/CODE.orig CODE patch/CODE.patch
```

`verify.py` must report `same size: True`, only `rwap1996` as a bad CRC (it is a
size-0 metadata block that is invalid in the original too), and zero
untranslated table keys.

## Technical notes

* `CODE` is an archive of 112 bytecode script blocks. Text is emitted by the
  `0x28` (`SET_TEXT`) opcode followed by a NUL-terminated CP437 string.
* Each block carries a CRC-32 (polynomial `0xEDB88320`, init 0, no final XOR).
  All are valid except the size-0 `rwap1996` block, which is invalid in the
  original file too.
* Replacements never change the file size. Each English string is padded to the
  original byte length so every internal script offset stays valid.
* The kitchen recipe page is drawn in a narrow (~40 column) window, and two
  original German lines are wider than that window even in the German game. Both
  were split into two `SET_TEXT` calls *inside the same byte slot* using the
  `{{NUL}}` macro in the translation table, so they fit without moving any
  offsets.
* Only CP437 glyphs render. The translation sticks to plain ASCII; no em-dashes
  or curly quotes.
* Speech impediments and the `Panzerfaust` → "bazooka" pun are preserved.
  STARHAUS typing-effect chunks still concatenate into a readable sentence.

## Credits and legal

This is an unofficial, non-commercial fan translation. It is not affiliated
with or endorsed by the original authors or publishers. **Bazooka Sue** and all
of its assets remain the property of their respective rights holders.

The repository distributes the modified script (`CODE`), a binary patch, the
translation data and the tools. If you are a rights holder and would like
something removed, please open an issue.

The Python code in `tools/` is released under the MIT License (see
[`LICENSE`](LICENSE)). The game data — including `CODE` and the original German
strings — is **not** covered by that license.
