#!/usr/bin/env python3
"""
Music Library Organizer
Organizes music files from a landing zone into a structured A-Z/Artist/Album library
"""

import os
import re
import shutil
from pathlib import Path
from typing import Optional, Tuple, List, Dict, Any


__version__ = "1.0.0"
__author__ = "Music Organizer Team"


def clean_filename(filename: str) -> str:
    """
    Clean up filename for Windows compatibility.
    
    Args:
        filename: The filename to clean
        
    Returns:
        Cleaned filename with invalid characters removed
    """
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '')
    # Remove extra spaces
    filename = ' '.join(filename.split())
    return filename


def extract_track_and_title(filename: str) -> Tuple[Optional[str], Optional[str], str]:
    """
    Extract track number and title from filename.
    
    Args:
        filename: The filename to parse
        
    Returns:
        Tuple of (track_number, title, extension)
    """
    name, ext = os.path.splitext(filename)
    
    patterns = [
        r'^(?:.*?)\s*-\s*(?:.*?)\s*-\s*(\d+)\s*-\s*(.*)$',  # Artist - Album - 01 - Title
        r'^(\d+)\s*-\s*(?:.*?)\s*-\s*(.*)$',                # 01 - Artist - Title
        r'^(\d+)\.\s*(?:.*?)\s*-\s*(.*)$',                  # 01. Artist - Title
        r'^(\d+)[\s\-\.]+(.*)$'                             # 01. Title or 01 - Title
    ]
    
    track_num = None
    title = None
    
    for pattern in patterns:
        match = re.match(pattern, name)
        if match:
            track_num = match.group(1).strip()
            title = match.group(2).strip()
            break
    
    # If no pattern matched, try to find any number at the start
    if not track_num:
        match = re.match(r'^(\d+)', name)
        if match:
            track_num = match.group(1)
            title = re.sub(r'^(\d+)[\s\-\.]+', '', name)
    
    # Clean up title
    if title:
        # Remove common suffixes
        title = re.sub(r'\s*[-–]\s*(Lyric Video|Official Audio|Official Video|Full Album|Remastered|Deluxe Edition|Special Edition)$', '', title, flags=re.IGNORECASE)
        title = re.sub(r'\s*[\(\[].*?[\)\]]$', '', title)  # Remove parenthetical content at end
        title = title.strip('- ')
        title = clean_filename(title)
    
    return track_num, title, ext


def rename_files_in_folder(folder_path: str, dry_run: bool = False) -> int:
    """
    Rename all audio files in a folder to '01. Title.ext' format.
    
    Args:
        folder_path: Path to the folder containing files
        dry_run: If True, only preview changes without making them
        
    Returns:
        Number of files successfully renamed
    """
    try:
        files = [f for f in os.listdir(folder_path) if f.endswith(('.mp3', '.m4a', '.webm', '.flac', '.wav', '.aac', '.ogg', '.opus'))]
    except FileNotFoundError:
        print(f"   ❌ Folder not found: {folder_path}")
        return 0
    
    if not files:
        # Check if there are any subdirectories (possible multi-disc albums)
        subdirs = [d for d in os.listdir(folder_path) if os.path.isdir(os.path.join(folder_path, d))]
        if subdirs:
            print(f"   ℹ️ Found subdirectories (possible multi-disc album): {', '.join(subdirs)}")
            total_renamed = 0
            for subdir in subdirs:
                subdir_path = os.path.join(folder_path, subdir)
                print(f"   📁 Processing subdirectory: {subdir}")
                total_renamed += rename_files_in_folder(subdir_path, dry_run)
            return total_renamed
        print(f"   ℹ️ No audio files found in {folder_path}")
        return 0
    
    print(f"   📁 Found {len(files)} audio files")
    
    renamed_count = 0
    for filename in sorted(files):
        track_num, title, ext = extract_track_and_title(filename)
        
        if track_num and title:
            # Pad track number to 2 digits
            track_num = track_num.zfill(2)
            new_name = f"{track_num}. {title}{ext}"
            
            old_path = os.path.join(folder_path, filename)
            new_path = os.path.join(folder_path, new_name)
            
            # Skip if already in correct format
            if old_path == new_path:
                print(f"      ⏭️ Already correct: {filename}")
                renamed_count += 1
                continue
                
            # Handle potential name conflicts
            counter = 1
            original_new_path = new_path
            while os.path.exists(new_path):
                name_without_ext, ext = os.path.splitext(original_new_path)
                new_path = f"{name_without_ext}_{counter}{ext}"
                counter += 1
                
            if dry_run:
                print(f"      🔍 Would rename: {filename} → {os.path.basename(new_path)}")
                renamed_count += 1
            else:
                try:
                    os.rename(old_path, new_path)
                    print(f"      ✅ Renamed: {filename} → {os.path.basename(new_path)}")
                    renamed_count += 1
                except Exception as e:
                    print(f"      ❌ Failed to rename {filename}: {e}")
        else:
            print(f"      ⚠️ Skipping: {filename} (could not extract track number)")
    
    return renamed_count


def extract_artist_and_album(folder_name: str) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    """
    Extract artist and album name from folder name.
    
    Args:
        folder_name: The folder name to parse
        
    Returns:
        Tuple of (artist, album, year)
    """
    # Pattern: "Artist - Album [YEAR]" or "Artist - Album (YEAR)"
    patterns = [
        r'^(.*?)\s*[-–]\s*(.*?)\s*[\[\(](\d{4})[\]\)]\s*$',  # Artist - Album [YEAR]
        r'^(.*?)\s*[-–]\s*(.*?)\s*[-–]\s*(\d{4})\s*$',       # Artist - Album - YEAR
        r'^(.*?)\s*[-–]\s*(.*?)$'                            # Artist - Album (no year)
    ]
    
    for pattern in patterns:
        match = re.match(pattern, folder_name)
        if match:
            if len(match.groups()) == 3:
                artist = match.group(1).strip()
                album = match.group(2).strip()
                year = match.group(3)
                return artist, album, year
            elif len(match.groups()) == 2:
                artist = match.group(1).strip()
                album = match.group(2).strip()
                return artist, album, None
    
    # Try to extract year from various formats
    # Look for -YYYY, _YYYY, [YYYY], (YYYY), -YYYY-anything, etc.
    year_patterns = [
        r'[-_]\s*(\d{4})\s*[-_]',           # -2022- or -2022_ or _2022_ or _2022-
        r'[-_]\s*(\d{4})\s*$',              # -2022 or _2022 at end
        r'[\[\(]\s*(\d{4})\s*[\]\)]',       # [2022] or (2022)
        r'\s*[-–]\s*(\d{4})\s*$',           # - 2022 at end
        r'\b(\d{4})\b'                      # Any 4-digit number
    ]
    
    year = None
    folder_clean = folder_name
    
    for pattern in year_patterns:
        year_match = re.search(pattern, folder_name)
        if year_match:
            year = year_match.group(1)
            # Remove the year and any separators from the folder name
            folder_clean = re.sub(r'[-_]\s*\d{4}\s*[-_]', '', folder_name)
            folder_clean = re.sub(r'[-_]\s*\d{4}\s*$', '', folder_clean)
            folder_clean = re.sub(r'\s*[\[\(]\s*\d{4}\s*[\]\)]\s*', '', folder_clean)
            folder_clean = re.sub(r'\s*[-–]\s*\d{4}\s*$', '', folder_clean)
            folder_clean = folder_clean.strip('- _')
            break
    
    # If we found a year, try to split the cleaned name into artist and album
    if year:
        # If there's a dash or underscore, split into artist and album
        if ' - ' in folder_clean or ' – ' in folder_clean or '_' in folder_clean:
            # Replace underscores with spaces for cleaner splitting
            folder_clean = folder_clean.replace('_', ' ')
            # Split on dash
            parts = re.split(r'\s*[-–]\s*', folder_clean)
            if len(parts) >= 2:
                artist = parts[0].strip()
                album = ' - '.join(parts[1:]).strip()
                return artist, album, year
        return None, folder_clean, year
    
    # If no year found, try to split the original name
    if ' - ' in folder_name or ' – ' in folder_name or '_' in folder_name:
        folder_clean = folder_name.replace('_', ' ')
        parts = re.split(r'\s*[-–]\s*', folder_clean)
        if len(parts) >= 2:
            artist = parts[0].strip()
            album = ' - '.join(parts[1:]).strip()
            return artist, album, None
    
    return None, folder_name, None


def get_artist_from_files(folder_path: str) -> Optional[str]:
    """
    Try to extract artist name from file names if folder name doesn't have it.
    
    Args:
        folder_path: Path to the folder containing files
        
    Returns:
        Artist name if found, None otherwise
    """
    try:
        files = [f for f in os.listdir(folder_path) if f.endswith(('.mp3', '.m4a', '.flac', '.wav'))]
        if files:
            # Check if first file has artist in the pattern
            for pattern in [
                r'^(.*?)\s*[-–]\s*(?:.*?)\s*[-–]\s*\d+',  # Artist - Album - 01
                r'^(.*?)\s*[-–]\s*\d+',                    # Artist - 01
                r'^(\d+)\s*[-–]\s*(.*?)\s*[-–]',          # 01 - Artist - Title
            ]:
                match = re.match(pattern, files[0])
                if match:
                    return match.group(1).strip()
    except:
        pass
    return None


def get_album_with_year(album: str, year: Optional[str]) -> str:
    """
    Format album name with year if available.
    
    Args:
        album: Album name
        year: Year or None
        
    Returns:
        Album name with year appended if year exists
    """
    if year:
        # Check if year is already in the album name
        if re.search(r'\[\d{4}\]$', album) or re.search(r'\(\d{4}\)$', album):
            return album
        return f"{album} [{year}]"
    return album


def prompt_for_missing_info(folder_name: str, artist: Optional[str], album: Optional[str], year: Optional[str]) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    """
    Prompt user for missing artist, album, or year information.
    
    Args:
        folder_name: Original folder name
        artist: Extracted artist or None
        album: Extracted album or None
        year: Extracted year or None
        
    Returns:
        Tuple of (artist, album, year) with user-provided values
    """
    print(f"\n   📝 Could not fully parse: {folder_name}")
    
    if not artist:
        artist = input(f"   Enter artist name: ").strip()
        if not artist:
            artist = None
    
    if not album:
        album = input(f"   Enter album name: ").strip()
        if not album:
            album = None
    
    if not year:
        year_input = input(f"   Enter year (or press Enter to skip): ").strip()
        if year_input and year_input.isdigit():
            year = year_input
    
    return artist, album, year


def process_landing_zone(
    landing_zone_path: str,
    music_library_path: str,
    move_to_library: bool = False,
    dry_run: bool = False,
    interactive: bool = True
) -> Dict[str, Any]:
    """
    Process all folders in the landing zone's "complete" folder and optionally move to main library.
    
    Args:
        landing_zone_path: Path to the landing zone directory
        music_library_path: Path to the main music library
        move_to_library: If True, move processed folders to library
        dry_run: If True, only preview changes without making them
        interactive: If True, prompt user for missing information
        
    Returns:
        Dictionary with processing statistics
    """
    landing_path = Path(landing_zone_path)
    library_path = Path(music_library_path)
    
    stats = {
        'processed': [],
        'skipped': [],
        'failed': [],
        'total_processed': 0,
        'total_renamed_files': 0,
        'total_moved': 0
    }
    
    if not landing_path.exists():
        print(f"❌ Landing zone not found: {landing_zone_path}")
        return stats
    
    # Look for the "complete" folder inside the landing zone (case insensitive)
    complete_folder = None
    for item in landing_path.iterdir():
        if item.is_dir() and item.name.lower() == "complete":
            complete_folder = item
            break
    
    if not complete_folder:
        print(f"❌ 'complete' folder not found in landing zone: {landing_path}")
        print(f"   Please create a 'complete' folder inside {landing_zone_path}")
        return stats
    
    print(f"🎵 Processing landing zone: {complete_folder}")
    print("=" * 60)
    
    # Find all subdirectories in the complete folder
    folders = [d for d in complete_folder.iterdir() if d.is_dir()]
    
    if not folders:
        print("ℹ️ No folders found in complete folder")
        return stats
    
    print(f"📁 Found {len(folders)} folders to process")
    
    for folder in folders:
        print(f"\n📂 Processing: {folder.name}")
        
        # First, rename files inside the folder
        renamed_count = rename_files_in_folder(str(folder), dry_run)
        stats['total_renamed_files'] += renamed_count
        
        if renamed_count > 0 or dry_run:
            # Extract artist and album info from folder name
            artist, album, year = extract_artist_and_album(folder.name)
            
            # If we couldn't extract artist from folder name, try to get it from files
            if not artist and not dry_run:
                artist = get_artist_from_files(str(folder))
            
            # If still missing info and interactive, ask the user
            if interactive and not dry_run and (not artist or not album):
                artist, album, year = prompt_for_missing_info(folder.name, artist, album, year)
            
            if not album:
                # If no album extracted, use the folder name
                album = folder.name
                # Remove year if present
                album = re.sub(r'\s*[\[\(]\s*\d{4}\s*[\]\)]\s*$', '', album)
                album = album.strip()
            
            # Clean up artist and album names
            if artist:
                artist = clean_filename(artist)
            if album:
                album = clean_filename(album)
            
            if artist and album:
                # Format album name with year
                album_with_year = get_album_with_year(album, year)
                
                # Determine the first letter for A-Z structure
                first_letter = artist[0].upper()
                
                # Only use A-Z and 0-9, ignore other characters
                if not first_letter.isalnum():
                    first_letter = "#"  # For artists starting with symbols
                
                # Create target path: /Music/A-Z/A/Artist/Album [Year]/
                target_path = library_path / "A-Z" / first_letter / artist / album_with_year
                
                if dry_run:
                    print(f"   🔍 DRY RUN: Would move to: {target_path}")
                    stats['processed'].append((folder.name, str(target_path)))
                    stats['total_processed'] += 1
                    stats['total_moved'] += 1
                elif move_to_library:
                    # Check if album already exists
                    if target_path.exists() and interactive:
                        print(f"   ⚠️ Album already exists: {target_path}")
                        overwrite = input(f"   Overwrite existing album? (y/n/skip): ").strip().lower()
                        if overwrite == 'skip':
                            print(f"   ⏭️ Skipping {folder.name}")
                            stats['skipped'].append(folder.name)
                            continue
                        elif overwrite != 'y':
                            print(f"   ⏭️ Skipping {folder.name}")
                            stats['skipped'].append(folder.name)
                            continue
                    elif target_path.exists():
                        # Non-interactive mode - skip
                        print(f"   ⏭️ Skipping {folder.name} (album already exists)")
                        stats['skipped'].append(folder.name)
                        continue
                    
                    print(f"   🚀 Moving to: {target_path}")
                    
                    try:
                        # Create destination directory
                        target_path.mkdir(parents=True, exist_ok=True)
                        
                        # Move all contents
                        for item in folder.iterdir():
                            dest = target_path / item.name
                            if item.is_file():
                                # Handle duplicate files
                                if dest.exists():
                                    base, ext = os.path.splitext(item.name)
                                    counter = 1
                                    while dest.exists():
                                        new_name = f"{base}_{counter}{ext}"
                                        dest = target_path / new_name
                                        counter += 1
                                shutil.move(str(item), str(dest))
                            elif item.is_dir():
                                # For subdirectories (multi-disc), merge contents
                                if dest.exists():
                                    # Merge subdirectories
                                    for sub_item in item.iterdir():
                                        sub_dest = dest / sub_item.name
                                        if sub_dest.exists():
                                            base, ext = os.path.splitext(sub_item.name)
                                            counter = 1
                                            while sub_dest.exists():
                                                new_name = f"{base}_{counter}{ext}"
                                                sub_dest = dest / new_name
                                                counter += 1
                                        shutil.move(str(sub_item), str(sub_dest))
                                    item.rmdir()
                                else:
                                    shutil.move(str(item), str(dest))
                        
                        # Remove the now-empty source folder
                        if not any(folder.iterdir()):
                            folder.rmdir()
                            print(f"   ✅ Moved and organized: {folder.name} → {target_path}")
                            stats['processed'].append((folder.name, str(target_path)))
                            stats['total_processed'] += 1
                            stats['total_moved'] += 1
                        else:
                            print(f"   ⚠️ Source folder not empty after moving: {folder.name}")
                            stats['processed'].append((folder.name, str(target_path)))
                            stats['total_processed'] += 1
                            stats['total_moved'] += 1
                        
                    except Exception as e:
                        print(f"   ❌ Failed to move folder: {e}")
                        stats['failed'].append(folder.name)
                else:
                    print(f"   ℹ️ Would move to: {target_path} (use --move to actually move)")
                    stats['processed'].append((folder.name, str(target_path)))
                    stats['total_processed'] += 1
            else:
                print(f"   ⚠️ Cannot determine artist/album for: {folder.name}")
                print(f"   ℹ️ Processed files but folder remains in complete folder")
                stats['skipped'].append(folder.name)
        else:
            print(f"   ⚠️ No files were renamed in: {folder.name}")
            stats['skipped'].append(folder.name)
    
    print("\n" + "=" * 60)
    print(f"✅ Processed {stats['total_processed']} folders")
    print(f"📝 Renamed {stats['total_renamed_files']} files")
    if stats['skipped']:
        print(f"⏭️ Skipped {len(stats['skipped'])} folders: {', '.join(stats['skipped'])}")
    if stats['failed']:
        print(f"❌ Failed {len(stats['failed'])} folders: {', '.join(stats['failed'])}")
    
    if not move_to_library and not dry_run and stats['processed']:
        print("\n📋 Folders are ready. To move them to the library, run with --move flag")
    elif dry_run:
        print("\n🔍 DRY RUN COMPLETE - No changes were made")
    
    return stats


def main():
    """Main entry point for command-line usage."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Organize music files from landing zone into A-Z/Artist/Album library',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                           # Process files in ./Landing Zone/complete
  %(prog)s --move                    # Process and move to library
  %(prog)s --landing /path/to/inbox  # Specify landing zone
  %(prog)s --library /music/library  # Specify library location
  %(prog)s --dry-run                 # Preview changes without making any
        """
    )
    
    parser.add_argument('--landing', default='./Landing Zone', 
                       help='Path to landing zone directory (default: ./Landing Zone)')
    parser.add_argument('--library', default='.', 
                       help='Path to main music library root (default: current directory)')
    parser.add_argument('--move', action='store_true', 
                       help='Move processed folders to the library')
    parser.add_argument('--dry-run', action='store_true', 
                       help='Preview changes without renaming or moving')
    parser.add_argument('--non-interactive', action='store_true',
                       help='Run without interactive prompts')
    
    args = parser.parse_args()
    
    landing_zone = os.path.abspath(args.landing)
    library = os.path.abspath(args.library)
    
    print(f"📂 Landing zone: {landing_zone}")
    print(f"📚 Music library: {library}")
    
    if args.dry_run:
        print("🔍 DRY RUN MODE - No files will be renamed or moved")
        confirm = 'y'  # Auto-confirm for dry run
    elif args.non_interactive:
        confirm = 'y'  # Auto-confirm for non-interactive mode
        print("⏭️ Non-interactive mode - proceeding without prompts")
    elif args.move:
        confirm = input(f"\n⚠️ This will MOVE processed folders from '{landing_zone}/complete' to '{library}'. Continue? (y/n): ").strip().lower()
    else:
        confirm = input(f"\nProcess files in '{landing_zone}/complete' without moving? (y/n): ").strip().lower()
    
    if confirm in ['y', 'yes']:
        stats = process_landing_zone(
            landing_zone, 
            library, 
            args.move, 
            args.dry_run,
            not args.non_interactive
        )
        return 0 if stats['total_processed'] > 0 else 1
    else:
        print("❌ Operation cancelled")
        return 1


if __name__ == "__main__":
    exit(main())