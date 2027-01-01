# ModelShelf

[![Tests](https://github.com/borgej/modelshelf/actions/workflows/tests.yml/badge.svg)](https://github.com/borgej/modelshelf/actions/workflows/tests.yml)
[![Security scan](https://github.com/borgej/modelshelf/actions/workflows/security.yml/badge.svg)](https://github.com/borgej/modelshelf/actions/workflows/security.yml)
[![Release build](https://github.com/borgej/modelshelf/actions/workflows/release.yml/badge.svg)](https://github.com/borgej/modelshelf/actions/workflows/release.yml)
[![Latest release](https://img.shields.io/github/v/release/borgej/modelshelf?label=latest%20release)](https://github.com/borgej/modelshelf/releases/latest)

A local library for your 3D printing files. Point it at the folders where your
downloads pile up and it gives you thumbnails, search, tags and a real 3D
preview for every STL, 3MF, OBJ, G-code file and ZIP download.

Everything runs on your own PC. No account, no cloud, no uploads.

![The ModelShelf library in dark mode, with the details panel open](docs/screenshots/library-dark.png)

## Download

| System | Download | Notes |
| :-- | :-- | :-- |
| Windows 10 and 11 | **[ModelShelf.exe](https://github.com/borgej/modelshelf/releases/latest/download/ModelShelf.exe)** | A single file. Nothing to install: save it anywhere and run it. |
| Linux (64-bit) | **[ModelShelf-linux-x86_64.tar.gz](https://github.com/borgej/modelshelf/releases/latest/download/ModelShelf-linux-x86_64.tar.gz)** | Unpack, then run `./ModelShelf`, or `./install.sh` to add it to your application menu. |

Older versions are on the [releases page](https://github.com/borgej/modelshelf/releases).

**Windows:** the build is not code signed, so SmartScreen may show "Windows
protected your PC" the first time. Choose **More info** and then **Run anyway**.
See [Is it safe to run?](#is-it-safe-to-run) for how to verify the download.

**Linux:** built on Ubuntu 22.04, so it needs glibc 2.35 or newer (Ubuntu 22.04,
Debian 12, Fedora 36, Mint 21 and later). The `README.txt` inside the download
lists the few system libraries it expects, in case it does not start.

## Is it safe to run?

Being careful with a program from someone you do not know is sensible. No scan
can prove that software is harmless, so instead of asking you to trust a badge,
ModelShelf is set up so you can check things yourself.

**The downloads are built in the open.** Every release is built by GitHub
Actions on GitHub's own machines, straight from the source code in this
repository. Nothing is built on a private computer and uploaded by hand. The
[build log](https://github.com/borgej/modelshelf/actions/workflows/release.yml) of every release is public.

**What is checked automatically:**

| Check | What it tells you |
| :-- | :-- |
| Build provenance | A signed record, stored in a public transparency log, that a file was built by this repository's workflow from one specific commit. It cannot be forged by replacing the file afterwards. |
| SHA-256 checksums | Each release lists a fingerprint for every file, so you can see that your download is the file that was published. |
| Microsoft Defender | The Windows build is scanned before it is published. A build that Defender flags is not released. |
| CodeQL | GitHub's code scanner reads the source for security bugs on every change and once a week. |
| pip-audit | The libraries ModelShelf uses are compared with the public database of known vulnerabilities, on every change and once a week. |
| VirusTotal | Every release file is uploaded to [VirusTotal](https://www.virustotal.com/), where about 70 antivirus engines scan it. The reports are linked from the release notes. |

The weekly runs pause if the project has had no activity for 60 days, which is a
GitHub rule, until they are switched on again. Changes are checked regardless. The result of each check for a release is written in its
[release notes](https://github.com/borgej/modelshelf/releases). These checks apply from version 0.2.3
(VirusTotal from 0.2.4); earlier releases do not have them.

**Check your download yourself:**

Compare the fingerprint with the one in the release notes. On Windows, in
PowerShell:

```
Get-FileHash ModelShelf.exe -Algorithm SHA256
```

On Linux:

```
sha256sum ModelShelf-linux-x86_64.tar.gz
```

Confirm that the file was built from this source code, with the
[GitHub CLI](https://cli.github.com/):

```
gh attestation verify ModelShelf.exe --repo borgej/modelshelf
```

**Reading a VirusTotal report.** A report that says 1 or 2 out of about 70 is
normal for this kind of program and not a sign that something is wrong. The
Windows download is packaged with PyInstaller, a tool that is also used to
package malware, and a few small engines flag everything made with it. Look at
which engines react and what the well known ones (Microsoft, Kaspersky,
BitDefender, ESET, Malwarebytes and so on) say. The Linux download is built from
exactly the same code without that Windows wrapper, so its report is a useful
comparison. If a well known engine ever flags a ModelShelf release, please
[open an issue](https://github.com/borgej/modelshelf/issues).

**What these checks do not tell you.** They show that the download matches the
public source and that known malware scanners and code scanners found nothing.
They are not a review of every line by an independent party. The firmest check
is still the one open source allows: read the code, or [build it
yourself](#run-from-source) and compare.

**Why Windows warns about it anyway.** The build is not code signed, because a
signing certificate costs money. That is the only reason for the SmartScreen
message, and it says nothing about what the program does.

By design, ModelShelf contains no code that connects to the internet, never
changes your model files (it only moves one to the Recycle Bin when you ask),
and keeps its own data in one folder on your PC. See
[Your files stay yours](#your-files-stay-yours).

## Support ModelShelf

ModelShelf is free, and I build it in my spare time. If you use it and like it,
please consider buying me a coffee. It keeps the project going and tells me the
work is worth continuing.

<a href="https://buymeacoffee.com/beejeey"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy me a coffee" height="48"></a>

You will find the same link inside the app, behind the cup button in the top bar
and in the About window.

Not in a position to chip in? A star on this repository, or telling another maker
about ModelShelf, helps just as much. Found a bug or missing a feature? Open an
[issue](https://github.com/borgej/modelshelf/issues).

## What it does

### See every model, not just file names

ModelShelf renders its own thumbnail for each file on your graphics card, so the
whole library looks consistent.

* **STL, 3MF and OBJ** are drawn as 3D models. 3MF files keep their filament
  colours, including multi-colour projects from Bambu Studio, OrcaSlicer and
  ElegooSlicer.
* **G-code** is drawn from the toolpath itself, so you see the actual print,
  along with print time and filament weight from the slicer.
* **ZIP downloads** from Thingiverse, Printables and MakerWorld show the models
  inside, without unpacking anything. ZIP files that contain no 3D files
  (drivers, installers and so on) are left out of the library.
* **CAD files** such as STEP, F3D and SCAD are listed so you can find them, but
  have no preview.

### A 3D preview you can turn around

Select a model and the details panel shows it in 3D. Drag to rotate, right-drag
to pan and scroll to zoom. Below it you get the photos that came with the download, the
size in millimetres, volume, an estimate of how much filament it needs, the
designer, and your own tags and notes.

![The library in light mode, showing a G-code toolpath preview](docs/screenshots/library-light.png)

### Find things again

* Search across file names, folders, designers, tags and notes. Put a minus in
  front of a word to exclude it, for example `holder -phone`.
* Filter by file type, favourites, your print queue or what you have already printed.
* Filter by filament colour: one swatch for every colour in your library, with near-identical shades grouped together. Pick several to see models in any of them. Works for files that store colours, such as 3MF and G-code.
* Browse by folder, by designer or by tag. What you picked is shown above the
  models, and one click removes it.
* Sort by name, date, file size, model size, folder or designer.

![Searching the library for "holder"](docs/screenshots/search.png)

### Keep track of what to print

Mark models as **To print** or **Printed**, star your favourites, add tags and
write notes such as the settings that worked. If you move or rename a file
later, ModelShelf recognises it by its content and keeps your tags and notes.

While no model is selected, the details panel lists your print queue, or the
newest files when the queue is empty.

### Open straight in your slicer

One click (or Ctrl+O) opens the selected models in your slicer. ModelShelf finds
ElegooSlicer, OrcaSlicer, Bambu Studio, PrusaSlicer, Cura and others on its own,
and you can also drag cards from the library into a slicer window. If your
printer has a web page on your network, add its address in Settings to get a
button for it in the top bar.

### Clean up duplicates

Downloaded the same model three times? ModelShelf compares the actual content of
the files, not the names, and shows how much space the extra copies take.
Anything you remove goes to the Windows Recycle Bin, so it can be restored.

![The duplicate finder](docs/screenshots/duplicates.png)

### And the rest

* Dark and light theme, or follow Windows.
* Adjustable card size.
* Filament estimates for PLA, PETG, ABS, ASA, TPU and more, with your own infill
  and wall thickness.

![Settings](docs/screenshots/settings.png)

## Your files stay yours

* ModelShelf only reads your model files. It never changes, moves or renames
  them. The one exception is when you choose to send a file to the Recycle Bin
  (the trash on Linux).
* Nothing is sent anywhere. The app makes no network connections. The only link
  to the outside is the optional printer button, which opens the address you
  typed in your own web browser.
* The library database, thumbnails and settings live in
  `%LOCALAPPDATA%\ModelShelf` on Windows and `~/.local/share/ModelShelf` on
  Linux. Delete that folder to start over. The About window shows the exact
  place and can open it for you.
* If a library folder is unavailable, for example an unplugged USB drive, its
  models and tags are kept until the folder is back.

## Getting started

1. Run `ModelShelf.exe` (Windows) or `./ModelShelf` (Linux).
2. Click **Add folder** and choose a folder with models. You can also drop a
   folder onto the window. Sub-folders are included.
3. Wait for the first scan. It reads every file once to build thumbnails, which
   can take a few minutes for a large collection. After that, only new and
   changed files are read, and a rescan takes seconds.

A tip for cloud drives such as Google Drive or OneDrive: reading a file makes the
drive download it, so add just the folder with your models rather than the whole
drive.

### Keyboard shortcuts

Everything can be reached with Tab, and a ring shows where you are.

| Key | Action |
| :-- | :-- |
| Ctrl+F | Search |
| Enter or double-click | Open the file with its default app |
| Ctrl+O | Open in your slicer |
| Ctrl+E | Show in the file manager |
| Ctrl+Shift+C | Copy the file path |
| Delete | Move to the Recycle Bin or trash (asks first) |
| F5 | Scan the library |

## Requirements

* Windows 10 or 11, or a 64-bit desktop Linux with glibc 2.35 or newer.
* A graphics card with OpenGL 3.3, which covers practically anything made in the
  last ten years. Without it the app still works, but shows no rendered previews.

## Under the hood

ModelShelf is a native desktop application written in Python. There is no web
view, no bundled browser and no background service.

### Built with

| Part | Technology |
| :-- | :-- |
| Language | Python 3.13 |
| User interface | Qt 6 through [PySide6](https://doc.qt.io/qtforpython/) (Qt Widgets, with a custom painted card grid) |
| 3D rendering | OpenGL 3.3 core profile through [moderngl](https://github.com/moderngl/moderngl), with shaders written in GLSL |
| Mesh maths | [NumPy](https://numpy.org/) |
| Images | [Pillow](https://python-pillow.org/) |
| Library database | SQLite (from the Python standard library), in WAL mode |
| Icons | Hand drawn SVG, tinted at run time with Qt SVG |
| Packaging | [PyInstaller](https://pyinstaller.org/), one self-contained file per system |
| Tests and builds | pytest and GitHub Actions |
| Small helpers | [psutil](https://github.com/giampaolo/psutil) for low priority scanning, [Send2Trash](https://github.com/arsenetar/send2trash) for the Recycle Bin |

### File formats

All file readers are written for this project, so there is no dependency on a
mesh library or a CAD kernel.

| Format | What is read |
| :-- | :-- |
| STL | Binary and ASCII |
| 3MF | Meshes, components and transforms, build plates, base materials and colour groups, plus the Bambu Studio, OrcaSlicer and ElegooSlicer extensions for filament colours, painted colours, plates and slicing results |
| OBJ | Vertices and faces, with polygons split into triangles |
| G-code | Embedded thumbnails, print time and filament use, and the extrusion moves themselves for the toolpath preview. Tested mostly with PrusaSlicer output; the layer markers of OrcaSlicer, Bambu Studio and Cura are recognised too |
| ZIP | The models inside, read straight from the archive |
| STEP, F3D, SCAD and other CAD files | Listed only |

### How it works

* **Scanning** runs in a pool of up to twelve worker processes, leaving two CPU
  cores free, at low priority so the PC stays responsive. Each file is read once, and that
  single read produces the content hash, the geometry figures and the thumbnail.
* **Rescans are incremental.** A file whose size and modification time have not
  changed is not opened again, so checking a library of several thousand files
  takes about a second.
* **Thumbnails** are rendered off screen on the graphics card, with 8x
  multisampling on top of 2x supersampling, and stored as 384 pixel PNG files
  with a transparent background. That is why one set of thumbnails works in both
  the dark and the light theme.
* **The 3D preview** uses the same shaders as the thumbnails, drawn live in the
  window.
* **Duplicates** are found by SHA-256 of the file content. The same hash lets
  ModelShelf recognise a file that was moved or renamed and keep its tags.
* **Sizes** come from the mesh itself: bounding box, enclosed volume and surface
  area. The filament estimate is a solid shell (surface area times wall
  thickness) plus the chosen infill for the rest.
* **The card grid** is painted by a Qt item delegate instead of being built from
  widgets, so only the cards on screen cost anything and scrolling stays smooth
  with thousands of models.
* **Limits:** very large meshes are thinned to three million triangles for
  drawing, and files over 600 MB are listed and hashed but not previewed.

## Run from source

```
git clone https://github.com/borgej/modelshelf.git
cd modelshelf
python -m venv venv
venv\Scripts\pip install -r requirements.txt
venv\Scripts\python main.py
```

On Linux the same steps use `venv/bin/` instead of `venv\Scripts\`.
Python 3.12 or newer is needed. To run the tests:

```
venv\Scripts\pip install pytest
venv\Scripts\python -m pytest -q tests
```

To build the program yourself:

```
venv\Scripts\pip install pyinstaller
venv\Scripts\python build_exe.py
```

The result lands in `dist`. On Windows that is `ModelShelf.exe`, on Linux a
`.tar.gz`, each also saved with the version number in the file name. The build
is always made for the system it runs on.

### How a release is made

Releases make themselves. When the version number in `version.py` changes on
`main`, the [Release workflow](.github/workflows/release.yml) runs the tests,
builds ModelShelf on a clean Windows machine and a clean Linux machine, creates
the tag (for example `v1.2.3`) and publishes both builds on the releases page.
Pushes that leave the version number alone, such as a README change, do not
create a release.

`build_exe.py` raises the version number each time it builds, so the usual flow
is: build, commit, push.

The workflow can also be started by pushing a tag by hand, or with **Run
workflow** in the Actions tab, which rebuilds the current version and refreshes
the files of its release.

### How the code is laid out

* `core/` holds everything that does not need a window: the file format readers,
  the renderer, the scanner and the database. `core/system.py` gathers the few
  places where Windows and Linux differ.
* `ui/` is the Qt interface.
* `tests/` covers the format readers and the scanner's safety rules.
* `tools/make_screenshots.py` regenerates the pictures in this README.

## License

ModelShelf is released under the
[PolyForm Noncommercial License 1.0.0](LICENSE.md).

In short: you are free to use it, study it, change it and share it for any
noncommercial purpose, such as personal use, hobby projects, education and
research. You may not sell it or use it commercially. If you would like to do
that, get in touch first.

The libraries ModelShelf is built on have their own licenses, listed in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

The models shown in the screenshots belong to their designers, who are credited
on each card. They are not part of this project.
