#!/usr/bin/env python3
"""
Fix Album Sequence for Shockz OpenSwim Pro

Since the device uses an unknown sorting algorithm, this script renames files
to ensure they play in proper album sequence (1,2,3,4,5... or 3,4,5,6,7,8,9,1,2...)
regardless of which track it starts with.

Usage:
    python fix_album_sequence.py [directory]
"""

import os
import sys
import re
from pathlib import Path

# Common audio file extensions
AUDIO_EXTENSIONS = {'.mp3', '.flac', '.wav', '.m4a', '.aac', '.ogg', '.wma'}

def is_audio_file(file_path):
    """Check if file is an audio file based on extension."""
    # Skip macOS metadata files that start with ._
    if file_path.name.startswith('._'):
        return False
    return file_path.suffix.lower() in AUDIO_EXTENSIONS

def extract_track_info(filename):
    """Extract track number and title from filename."""
    # Match patterns like "01. Title", "A1 Title", "B2 Title", etc.
    patterns = [
        r'^(\d+)\.?\s*(.+)$',           # "01. Title" or "01 Title"
        r'^([A-Z]\d+)\.?\s*(.+)$',      # "A1 Title" or "B2 Title"  
        r'^(\d+)\s*-\s*(.+)$',          # "01 - Title"
        r'^([A-Z]\d+)\s*-\s*(.+)$',     # "A1 - Title"
    ]
    
    for pattern in patterns:
        match = re.match(pattern, filename, re.IGNORECASE)
        if match:
            track_id = match.group(1)
            title = match.group(2)
            # Remove extension from title
            title = re.sub(r'\.(mp3|flac|wav|m4a|aac|ogg|wma)$', '', title, flags=re.IGNORECASE)
            return track_id.upper(), title.strip()
    
    return None, filename

def create_sequential_names(directory_path, verbose=True):
    """
    Create new filenames that will force sequential playback.
    Uses a simple alphabetical prefix system that any sorting algorithm should respect.
    """
    directory_path = Path(directory_path)
    
    if not directory_path.exists():
        print(f"Directory does not exist: {directory_path}")
        return []
    
    # Get all audio files
    audio_files = [f for f in directory_path.iterdir() 
                   if f.is_file() and is_audio_file(f)]
    
    if not audio_files:
        print(f"No audio files found in: {directory_path}")
        return []
    
    # Extract track info and sort by track number/ID
    track_info = []
    for audio_file in audio_files:
        track_id, title = extract_track_info(audio_file.name)
        if track_id:
            track_info.append((track_id, title, audio_file))
        else:
            # If we can't extract track info, sort alphabetically
            track_info.append((audio_file.name[:10], '', audio_file))
    
    # Sort by track ID (this handles A1, A2, B1, B2, 01, 02, etc.)
    track_info.sort(key=lambda x: x[0])
    
    if verbose:
        print(f"\nProcessing {len(track_info)} files in: {directory_path}")
        print("Current track order:")
        for i, (track_id, title, audio_file) in enumerate(track_info, 1):
            print(f"  {i:2d}. {track_id} - {title}")
    
    # Create new names using alphabetical prefixes that force sequential order
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    renames = []
    
    print(f"\n{'='*50}")
    print("CREATING SEQUENTIAL FILENAMES")
    print(f"{'='*50}")
    
    for i, (track_id, title, audio_file) in enumerate(track_info):
        if i < len(alphabet):
            # Use single letters for first 26 tracks
            prefix = alphabet[i]
        else:
            # Use double letters for more tracks (AA, AB, AC...)
            first_letter = alphabet[(i - 26) // 26]
            second_letter = alphabet[(i - 26) % 26]
            prefix = first_letter + second_letter
        
        # Create new filename: PREFIX_OriginalTrackID_Title.ext
        extension = audio_file.suffix
        if title:
            new_name = f"{prefix}_{track_id}_{title}{extension}"
        else:
            # If no title extracted, use original name
            original_name = audio_file.stem
            new_name = f"{prefix}_{original_name}{extension}"
        
        # Clean up filename (remove problematic characters)
        new_name = re.sub(r'[<>:"/\\|?*]', '_', new_name)
        new_path = directory_path / new_name
        
        renames.append((audio_file, new_path))
        
        if verbose:
            print(f"  {audio_file.name}")
            print(f"    -> {new_name}")
            print()
    
    return renames

def apply_renames(renames, verbose=True):
    """Apply the planned renames."""
    print(f"Applying {len(renames)} renames...")
    
    success_count = 0
    for old_path, new_path in renames:
        try:
            old_path.rename(new_path)
            success_count += 1
            if verbose:
                print(f"  ✓ Renamed: {old_path.name}")
        except Exception as e:
            print(f"  ✗ Error renaming {old_path.name}: {e}")
    
    print(f"\n✓ Successfully renamed {success_count}/{len(renames)} files!")
    return success_count

def revert_renames(directory_path, verbose=True):
    """Remove the alphabetical prefixes to restore closer-to-original names."""
    directory_path = Path(directory_path)
    
    audio_files = [f for f in directory_path.iterdir() 
                   if f.is_file() and is_audio_file(f)]
    
    reverts = []
    for audio_file in audio_files:
        # Check if filename starts with our pattern (A_ or AA_ etc.)
        match = re.match(r'^[A-Z]{1,2}_(.+)$', audio_file.name)
        if match:
            # Extract everything after the prefix
            rest_of_name = match.group(1)
            new_path = directory_path / rest_of_name
            reverts.append((audio_file, new_path))
    
    if not reverts:
        print("No files found with alphabetical prefixes to revert.")
        return
    
    print(f"Reverting {len(reverts)} files...")
    for old_path, new_path in reverts:
        try:
            old_path.rename(new_path)
            if verbose:
                print(f"  ✓ Reverted: {old_path.name}")
        except Exception as e:
            print(f"  ✗ Error reverting {old_path.name}: {e}")

def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Fix album sequence by creating alphabetically-sorted filenames"
    )
    parser.add_argument(
        'directory',
        nargs='?',
        default='.',
        help='Directory containing audio files'
    )
    parser.add_argument(
        '--revert',
        action='store_true',
        help='Revert files back to closer-to-original names'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be done without making changes'
    )
    
    args = parser.parse_args()
    
    directory = Path(args.directory).resolve()
    
    if not directory.exists():
        print(f"Error: Directory does not exist: {directory}")
        sys.exit(1)
    
    if args.revert:
        if args.dry_run:
            print("DRY RUN MODE - Would revert these files:")
            # Show what would be reverted
            audio_files = [f for f in directory.iterdir() 
                          if f.is_file() and is_audio_file(f)]
            for f in audio_files:
                match = re.match(r'^[A-Z]{1,2}_(.+)$', f.name)
                if match:
                    print(f"  {f.name} -> {match.group(1)}")
        else:
            response = input(f"Revert alphabetical prefixes in '{directory}'? (y/N): ")
            if response.lower() in ['y', 'yes']:
                revert_renames(directory)
            else:
                print("Operation cancelled.")
        return
    
    # Normal rename operation
    try:
        renames = create_sequential_names(directory)
        
        if not renames:
            return
        
        if args.dry_run:
            print("\\nDRY RUN MODE - No changes will be made")
            print("The above files would be renamed to force sequential playback.")
            return
        
        print(f"\\n⚠️  This will rename {len(renames)} files with alphabetical prefixes.")
        print("This should force your Shockz to play tracks in proper album sequence!")
        print("Use --revert to remove prefixes later if needed.")
        response = input(f"Continue with renaming in '{directory}'? (y/N): ")
        
        if response.lower() not in ['y', 'yes']:
            print("Operation cancelled.")
            return
        
        success_count = apply_renames(renames)
        
        if success_count > 0:
            print("\\n🎵 SUCCESS! Your album should now play in proper sequence!")
            print("Even if it starts with track 'C' or 'F', it will play C,D,E,F,G... etc.")
            print("Use --revert to remove the alphabetical prefixes if needed.")
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 