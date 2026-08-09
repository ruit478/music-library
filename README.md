# 🎵 Music Library Organizer

A Python script that automatically organizes your music files from a landing zone into a structured `A-Z/Artist/Album` library with standardized file naming.

## 📋 Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Folder Organization](#folder-organization)
- [Usage](#usage)
  - [Command Line](#command-line)
  - [Python Module](#python-module)
- [Workflow](#workflow)
- [Configuration](#configuration)
- [Examples](#examples)
- [Directory Structure](#directory-structure)
- [File Naming Patterns](#file-naming-patterns)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

## Overview

This tool helps you maintain a clean, organized music library by:

1. Processing new music placed in a `complete` folder inside your landing zone
2. Renaming files to a consistent `01. Title.ext` format
3. Extracting artist, album, and year information from folder names
4. Automatically organizing into `A-Z/Artist/Album [Year]` structure
5. Handling multi-disc albums, scene releases, and duplicate files

## Features

- ✅ **Batch Processing** — Process multiple albums at once
- ✅ **Smart File Renaming** — Standardizes track numbers and titles
- ✅ **Auto-Organization** — Moves files to `A-Z/Artist/Album` structure
- ✅ **Year Extraction** — Detects and preserves album years
- ✅ **Smart Year Detection** — Recognizes years in various formats (`-2022`, `_2022`, `[2022]`, etc.)
- ✅ **Scene Release Support** — Handles common scene naming conventions (e.g. `Artist-Album-2022-CR`)
- ✅ **Multi-Disc Support** — Handles albums with multiple CDs
- ✅ **Duplicate Handling** — Automatically renames conflicting files
- ✅ **Dry Run Mode** — Preview changes without making any
- ✅ **Interactive Prompts** — Asks for missing artist/album/year info when it can't be extracted
- ✅ **Non-Interactive Mode** — For automated/scripted use
- ✅ **Case-Insensitive "complete" Folder** — Uses a `complete` folder for staging, regardless of case
- ✅ **Windows Compatible** — Removes invalid characters from filenames
- ✅ **Extensive Format Support** — Works with most common audio formats
- ✅ **Importable Module** — Can be used as a Python library

## Installation

### Prerequisites
- Python 3.6 or higher
- No external libraries required (uses only standard library)

### Quick Install

1. **Download the script**:

   ```bash
   wget https://raw.githubusercontent.com/yourusername/music-organizer/main/organize_music.py
   # or
   curl -O https://raw.githubusercontent.com/yourusername/music-organizer/main/organize_music.py
   ```

2. **Make it executable** (Linux/Mac):

   ```bash
   chmod +x organize_music.py
   ```

3. **Create your directories**:

   ```bash
   mkdir -p Music/{A-Z,Landing\ Zone/complete}
   ```

4. Place the script in your Music directory or any location you prefer.

## Quick Start

```bash
# Preview what would happen (safe to run)
python organize_music.py --dry-run

# Process files in the "complete" folder (no moving)
python organize_music.py

# Process and move to library
python organize_music.py --move
```

## Folder Organization

### Landing Zone Structure

The script uses a `complete` folder approach for staging, so you can keep albums at different stages of readiness without the script touching the ones that aren't finished yet:

```
Landing Zone/
├── complete/                        # ✅ Script processes these folders
│   ├── Ready Album 1/
│   └── Ready Album 2/
├── in-progress/                     # ⏸️ Script ignores these
│   └── Still working/
└── to-sort/                         # ⏸️ Script ignores these
    └── Need tagging/
```

### Why "complete"?

This workflow allows you to:
1. **Stage music** in different states (`in-progress`, `to-sort`, `complete`)
2. **Only process** folders that are completely ready
3. **Keep working** on incomplete albums without the script touching them
4. **Batch process** multiple albums by moving them to `complete` when ready

The folder name is matched case-insensitively, so `Complete`, `COMPLETE`, and `complete` all work.

## Usage

### Command Line

```bash
# Basic usage
python organize_music.py [OPTIONS]

# Options:
--landing PATH          # Landing zone directory (default: ./Landing Zone)
--library PATH          # Music library directory (default: ./A-Z)
--move                  # Move processed folders to library
--dry-run               # Preview changes without making any
--non-interactive       # Run without interactive prompts

# Examples:
python organize_music.py --landing /path/to/inbox --library /path/to/library --move
python organize_music.py --dry-run --non-interactive
```

### Python Module

You can also import and use the script as a module:

```python
from organize_music import process_landing_zone, rename_files_in_folder

# Process a landing zone
stats = process_landing_zone(
    landing_zone_path="/path/to/Landing Zone",
    music_library_path="/path/to/A-Z",
    move_to_library=True,
    dry_run=False,
    interactive=True
)

print(f"Processed {stats['total_processed']} folders")
print(f"Renamed {stats['total_renamed_files']} files")
```

## Workflow

1. **Download new music** to a staging folder:

   ```bash
   # Move new albums to staging area
   cp -r /downloads/new_album "/Music/Landing Zone/in-progress/"
   ```

2. **Prepare and tag** your music files.

3. **Move to `complete`** when ready:

   ```bash
   mv "/Music/Landing Zone/in-progress/Artist - Album" "/Music/Landing Zone/complete/"
   ```

4. **Run the script** (preview first):

   ```bash
   cd /Music
   python organize_music.py --dry-run
   ```

5. **Process and organize**:

   ```bash
   python organize_music.py --move
   ```

The script will:
- Process all folders in `Landing Zone/complete/`
- Rename files to `01. Title.ext` format
- Extract artist, album, and year from folder names
- Ask for missing information if needed
- Move folders to `A-Z/Artist/Album [Year]/`
- Leave other folders (`in-progress/`, `to-sort/`) untouched

## Configuration

### Supported File Types

By default, the script supports:

```
.mp3, .m4a, .webm, .flac, .wav, .aac, .ogg, .opus
```

To add more formats, modify the `SUPPORTED_EXTENSIONS` in the script:

```python
SUPPORTED_EXTENSIONS = ('.mp3', '.m4a', '.your_format')
```

### Custom Patterns

The script recognizes these filename patterns (in order of priority):

**For track numbers:**
- `Artist - Album - 01 - Title`
- `01 - Artist - Title`
- `01. Artist - Title`
- `01. Title` or `01 - Title`

**For album folders:**
- `Artist - Album [2023]`
- `Artist - Album (2023)`
- `Artist - Album - 2023`
- `Artist-Album-2023-CR` (scene release)
- `Artist_Album_2023` (scene release)
- `Artist_Album-2023` (scene release)
- `Album [2023]`

## Examples

### Example 1: Simple Album

**Before:**
```
Landing Zone/
└── complete/
    └── The Beatles - Abbey Road/
        ├── 01 Come Together.mp3
        └── 02 Something.mp3
```

**After:**
```
A-Z/
└── T/
    └── The Beatles/
        └── Abbey Road/
            ├── 01. Come Together.mp3
            └── 02. Something.mp3
```

### Example 2: Multi-Disc Album

**Before:**
```
Landing Zone/
└── complete/
    └── Pink Floyd - The Wall/
        ├── CD1/
        │   ├── 01 In The Flesh.mp3
        │   └── 02 The Thin Ice.mp3
        └── CD2/
            ├── 01 Hey You.mp3
            └── 02 Comfortably Numb.mp3
```

**After:**
```
A-Z/
└── P/
    └── Pink Floyd/
        └── The Wall/
            ├── CD1/
            │   ├── 01. In The Flesh.mp3
            │   └── 02. The Thin Ice.mp3
            └── CD2/
                ├── 01. Hey You.mp3
                └── 02. Comfortably Numb.mp3
```

### Example 3: Complex Filenames

**Before:**
```
Landing Zone/
└── complete/
    └── Radiohead - OK Computer [1997]/
        ├── 01 - Radiohead - Airbag.mp3
        ├── 02 - Radiohead - Paranoid Android (Remastered).mp3
        └── 03. Radiohead - Subterranean Homesick Alien.mp3
```

**After:**
```
A-Z/
└── R/
    └── Radiohead/
        └── OK Computer [1997]/
            ├── 01. Airbag.mp3
            ├── 02. Paranoid Android.mp3
            └── 03. Subterranean Homesick Alien.mp3
```

### Example 4: Scene Release with Underscores

**Before:**
```
Landing Zone/
└── complete/
    └── Kendrick_Lamar-Mr._Morale_And_The_Big_Steppers-2022-CR/
        ├── 01. united_in_grief.mp3
        ├── 02. n95.mp3
        └── ...
```

**Command:**
```bash
python organize_music.py --move
```

**After:**
```
A-Z/
└── K/
    └── Kendrick Lamar/
        └── Mr. Morale And The Big Steppers [2022]/
            ├── 01. united_in_grief.mp3
            ├── 02. n95.mp3
            └── ...
```

## Directory Structure

The script expects and creates this structure:

```
/Music/                              # Your main music directory
├── A-Z/                             # Organized library (created by script)
│   ├── A/
│   │   ├── Artist Name/
│   │   │   ├── Album Name [2023]/   # Album folders with year
│   │   │   │   ├── 01. Track.mp3
│   │   │   │   └── 02. Track.mp3
│   │   │   └── Another Album [2020]/
│   │   └── Another Artist/
│   ├── B/
│   ├── C/
│   └── ...
├── Landing Zone/                    # Staging area
│   ├── complete/                    # ONLY THIS FOLDER IS PROCESSED (case insensitive)
│   │   ├── Artist - Album/          # Ready to be organized
│   │   └── Another Artist - Album/
│   ├── in-progress/                 # Not processed (ignored)
│   │   └── Still downloading/
│   └── to-sort/                     # Not processed (ignored)
│       └── Needs tagging/
└── organize_music.py                # The script
```

## File Naming Patterns

### Track Number Extraction

The script will extract track numbers from various formats:

| Input Format | Extracted |
|---|---|
| `01. Title.mp3` | Track: 01, Title: Title |
| `1 - Title.mp3` | Track: 1, Title: Title |
| `01 Title.mp3` | Track: 01, Title: Title |
| `Track 01 - Title.mp3` | Track: 01, Title: Title |
| `Artist - 01 - Title.mp3` | Track: 01, Title: Title |
| `01. Artist - Title.mp3` | Track: 01, Title: Title |

### Album Folder Patterns

The script extracts artist, album, and year from these folder formats:

| Input Folder | Artist | Album | Year |
|---|---|---|---|
| `Artist - Album [2023]` | Artist | Album | 2023 |
| `Artist - Album (2023)` | Artist | Album | 2023 |
| `Artist - Album - 2023` | Artist | Album | 2023 |
| `Artist-Album-2023-CR` | Artist | Album | 2023 |
| `Artist_Album_2023` | Artist | Album | 2023 |
| `Artist_Album-2023` | Artist | Album | 2023 |
| `Album [2023]` | (prompt) | Album | 2023 |
| `Artist - Album` | Artist | Album | (prompt) |

## Troubleshooting

### Common Issues

**Issue: "Permission denied"**

```bash
# Linux/Mac - Make script executable
chmod +x organize_music.py

# Windows - Run as Administrator
```

**Issue: Files not being recognized**
- Check if the file extension is in the supported list
- Add new extensions to the `SUPPORTED_EXTENSIONS` tuple

**Issue: Wrong artist/album extraction**
- Ensure folder names follow one of the recognized patterns
- The script will prompt you for missing information in interactive mode

**Issue: Script can't extract artist/album/year**
- The script will prompt you for the missing information
- You can enter the artist name, album name, and year manually
- In non-interactive mode, the script will skip folders it can't parse

**Issue: "complete" folder not found**
- The script looks for a `complete` folder (case insensitive)
- Create a folder called `complete` (lowercase) in your Landing Zone
- The script will work with `Complete`, `COMPLETE`, or `complete`

**Issue: Scene release naming not recognized**
- The script handles common scene formats, including:
  - `Artist-Album-2022-CR`
  - `Artist_Album-2022`
  - `Artist.Album.2022`
- If your format isn't recognized, the script will prompt you

**Issue: Duplicate files in library**
- The script automatically adds `_1`, `_2`, etc. to duplicates
- In interactive mode, you can choose to skip or overwrite

**Issue: Unicode/character encoding problems**
- Python 3 handles Unicode by default
- On Windows, use a modern terminal (PowerShell, Windows Terminal)

### Logging and Debug

```bash
# Save output to a log file
python organize_music.py --move > organize.log 2>&1

# Run in verbose mode (add to script)
python -v organize_music.py
```

## Contributing

### Ways to Contribute
- **Report bugs** — Open an issue on GitHub
- **Suggest features** — Submit feature requests
- **Improve code** — Submit pull requests
- **Add support** — Help with additional audio formats
- **Documentation** — Improve or translate documentation

### Development

```bash
# Clone the repository
git clone https://github.com/yourusername/music-organizer.git

# Run tests
python -m pytest tests/
```

### Code Style
- Follow PEP 8 guidelines
- Include docstrings for all functions
- Add type hints for better code clarity
- Write tests for new features

## License

This project is licensed under the MIT License — see the LICENSE file for details.

## Quick Reference

```bash
# Most common commands
python organize_music.py              # Process Landing Zone/complete
python organize_music.py --move       # Process and move to library
python organize_music.py --dry-run    # Preview changes

# Custom paths
python organize_music.py --landing /path/to/inbox --library /path/to/library

# Non-interactive mode (no prompts)
python organize_music.py --move --non-interactive

# Notes:
# - Script looks for a "complete" folder (case insensitive)
# - Will prompt for missing artist/album/year in interactive mode
# - Use --non-interactive for automated/headless operation
```

---

*Made with ❤️ for music lovers everywhere*
