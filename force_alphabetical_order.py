#!/usr/bin/env python3
"""
Force Alphabetical Order for Shockz OpenSwim Pro

Since the device uses an unknown sorting algorithm, this script renames files
to ensure they will be sorted alphabetically regardless of the device's
internal logic.

Usage:
    python force_alphabetical_order.py [directory]
"""

import os
import sys
from pathlib import Path
import re

# Common audio file extensions
AUDIO_EXTENSIONS = {'.mp3', '.flac', '.wav', '.m4a', '.aac', '.ogg', '.wma'}

def is_audio_file(file_path):
    """Check if file is an audio file based on extension."""
    # Skip macOS metadata files that start with ._
    if file_path.name.startswith('._'):
        return False
    return file_path.suffix.lower() in AUDIO_EXTENSIONS

def extract_track_number(filename):
    """Extract track number from filename if it exists."""
    # Look for patterns like "01.", "A1", "B2", etc.
    match = re.match(r'^([A-Z]?\d+)', filename)
    if match:
        return match.group(1)
    return None

def force_alphabetical_order(directory_path, verbose=True):
    """
    Rename files to force alphabetical sorting.
    """
    directory_path = Path(directory_path)
    
    if not directory_path.exists():
        print(f"Directory does not exist: {directory_path}")
        return
    
    # Get all audio files
    audio_files = [f for f in directory_path.iterdir() 
                   if f.is_file() and is_audio_file(f)]
    
    if not audio_files:
        print(f"No audio files found in: {directory_path}")
        return
    
    # Sort files alphabetically by current name
    audio_files.sort(key=lambda x: x.name.lower())
    
    print(f"\nProcessing {len(audio_files)} files in: {directory_path}")
    print("Current alphabetical order:")
    for i, f in enumerate(audio_files, 1):
        print(f"  {i:2d}. {f.name}")
    
    print("\n" + "="*50)
    print("RENAMING FILES TO FORCE CORRECT ORDER")
    print("="*50)
    
    # Create new names with zero-padded numbers
    renames = []
    for i, audio_file in enumerate(audio_files, 1):
        # Create new name with zero-padded prefix
        new_name = f"{i:03d}_{audio_file.name}"
        new_path = directory_path / new_name
        
        renames.append((audio_file, new_path))
        
        if verbose:
            print(f"  {audio_file.name} -> {new_name}")
    
    return renames

def apply_renames(renames, verbose=True):
    """Apply the planned renames."""
    print(f"\nApplying {len(renames)} renames...")
    
    for old_path, new_path in renames:
        try:
            old_path.rename(new_path)
            if verbose:
                print(f"  ✓ Renamed: {old_path.name} -> {new_path.name}")
        except Exception as e:
            print(f"  ✗ Error renaming {old_path.name}: {e}")

def revert_renames(directory_path, verbose=True):
    """Remove the numeric prefixes to restore original names."""
    directory_path = Path(directory_path)
    
    audio_files = [f for f in directory_path.iterdir() 
                   if f.is_file() and is_audio_file(f)]
    
    reverts = []
    for audio_file in audio_files:
        # Check if filename starts with our pattern (###_)
        match = re.match(r'^\d{3}_(.+)$', audio_file.name)
        if match:
            original_name = match.group(1)
            new_path = directory_path / original_name
            reverts.append((audio_file, new_path))
    
    if not reverts:
        print("No files found with numeric prefixes to revert.")
        return
    
    print(f"\nReverting {len(reverts)} files to original names...")
    for old_path, new_path in reverts:
        try:
            old_path.rename(new_path)
            if verbose:
                print(f"  ✓ Reverted: {old_path.name} -> {new_path.name}")
        except Exception as e:
            print(f"  ✗ Error reverting {old_path.name}: {e}")

def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Force alphabetical order by renaming files"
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
        help='Revert files back to original names (remove numeric prefixes)'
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
            print("DRY RUN MODE - Showing what would be reverted:")
            audio_files = [f for f in directory.iterdir() 
                          if f.is_file() and is_audio_file(f)]
            for f in audio_files:
                match = re.match(r'^\d{3}_(.+)$', f.name)
                if match:
                    print(f"  {f.name} -> {match.group(1)}")
        else:
            response = input(f"Revert file names in '{directory}'? (y/N): ")
            if response.lower() in ['y', 'yes']:
                revert_renames(directory)
            else:
                print("Operation cancelled.")
        return
    
    # Normal rename operation
    try:
        renames = force_alphabetical_order(directory)
        
        if not renames:
            return
        
        if args.dry_run:
            print("\nDRY RUN MODE - No changes will be made")
            return
        
        print(f"\n⚠️  This will rename {len(renames)} files with numeric prefixes.")
        print("Use --revert to restore original names later.")
        response = input(f"Continue with renaming in '{directory}'? (y/N): ")
        
        if response.lower() not in ['y', 'yes']:
            print("Operation cancelled.")
            return
        
        apply_renames(renames)
        
        print(f"\n✓ Successfully renamed {len(renames)} files!")
        print("Files now have numeric prefixes that should force correct playback order.")
        print("Use --revert to restore original names if needed.")
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 