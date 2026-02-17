#!/usr/bin/env python3
"""
Fix Song Timestamps for Shockz OpenSwim Pro

This script adjusts the modification timestamps of audio files in folders
to match their alphabetical order. This ensures that music players that
sort by timestamp (like some mp3 players) will play songs in the correct
alphabetical order.

Usage:
    python fix_song_timestamps.py [directory]
    
If no directory is specified, it will process the current directory.
"""

import os
import sys
import time
from pathlib import Path
from datetime import datetime, timedelta

# Common audio file extensions
AUDIO_EXTENSIONS = {'.mp3', '.flac', '.wav', '.m4a', '.aac', '.ogg', '.wma'}

def is_audio_file(file_path):
    """Check if file is an audio file based on extension."""
    # Skip macOS metadata files that start with ._
    if file_path.name.startswith('._'):
        return False
    return file_path.suffix.lower() in AUDIO_EXTENSIONS

def fix_timestamps_in_directory(directory_path, base_time=None, verbose=True):
    """
    Fix timestamps for audio files in a single directory.
    
    Args:
        directory_path: Path to the directory
        base_time: Base timestamp to start from (if None, uses current time)
        verbose: Whether to print progress
    
    Returns:
        datetime: The next available timestamp for the next directory
    """
    directory_path = Path(directory_path)
    
    if not directory_path.exists():
        print(f"Directory does not exist: {directory_path}")
        return base_time
    
    # Get all audio files in the directory
    audio_files = [f for f in directory_path.iterdir() 
                   if f.is_file() and is_audio_file(f)]
    
    if not audio_files:
        if verbose:
            print(f"No audio files found in: {directory_path}")
        return base_time
    
    # Sort files alphabetically (case-insensitive)
    audio_files.sort(key=lambda x: x.name.lower())
    
    if verbose:
        print(f"\nProcessing {len(audio_files)} files in: {directory_path}")
    
    # Set base time if not provided
    if base_time is None:
        base_time = datetime.now()
    
    # Adjust timestamps - one minute apart to ensure clear ordering
    current_time = base_time
    for i, audio_file in enumerate(audio_files):
        # Convert to timestamp
        timestamp = current_time.timestamp()
        
        # Set both access and modification time
        os.utime(audio_file, (timestamp, timestamp))
        
        if verbose:
            print(f"  {i+1:2d}. {audio_file.name} -> {current_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Increment time by 1 minute for next file
        current_time += timedelta(minutes=1)
    
    return current_time

def fix_timestamps_recursive(root_directory, verbose=True):
    """
    Fix timestamps for all audio files in directory tree.
    Process each folder separately to maintain organization.
    Recursively handles all subfolders at any depth.
    """
    root_path = Path(root_directory)
    
    if not root_path.exists():
        print(f"Root directory does not exist: {root_path}")
        return
    
    print(f"Starting timestamp fix for: {root_path}")
    print(f"Audio extensions: {', '.join(sorted(AUDIO_EXTENSIONS))}")
    
    # Start with current time
    current_time = datetime.now()
    
    # Process all directories using os.walk for complete recursion
    all_directories = []
    
    # Collect all directories in the tree
    for root, dirs, files in os.walk(root_path):
        # Sort directories at each level alphabetically
        dirs.sort(key=str.lower)
        all_directories.append(Path(root))
    
    # Sort all directories by their full path for consistent ordering
    all_directories.sort(key=lambda x: str(x).lower())
    
    if verbose:
        print(f"Found {len(all_directories)} directories to process")
    
    # Process each directory
    for directory in all_directories:
        current_time = fix_timestamps_in_directory(directory, current_time, verbose)
        
        # Add gap between different directories
        # Smaller gap for nested directories, larger gap for top-level directories
        depth = len(directory.relative_to(root_path).parts)
        if depth == 0:  # Root directory
            current_time += timedelta(minutes=2)
        elif depth == 1:  # Top-level subdirectories (albums)
            current_time += timedelta(minutes=5)
        else:  # Nested subdirectories
            current_time += timedelta(minutes=2)

def main():
    """Main function to handle command line arguments."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Fix audio file timestamps for proper alphabetical playback order"
    )
    parser.add_argument(
        'directory',
        nargs='?',
        default='.',
        help='Directory containing audio files (default: current directory)'
    )
    parser.add_argument(
        '-q', '--quiet',
        action='store_true',
        help='Suppress verbose output'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be done without making changes'
    )
    
    args = parser.parse_args()
    
    directory = Path(args.directory).resolve()
    verbose = not args.quiet
    
    if args.dry_run:
        print("DRY RUN MODE - No changes will be made")
        print()
    
    if not directory.exists():
        print(f"Error: Directory does not exist: {directory}")
        sys.exit(1)
    
    if not args.dry_run:
        # Confirm before making changes
        response = input(f"This will modify timestamps of audio files in '{directory}'. Continue? (y/N): ")
        if response.lower() not in ['y', 'yes']:
            print("Operation cancelled.")
            sys.exit(0)
    
    try:
        if args.dry_run:
            # For dry run, just list what we would process
            print("Would process the following directories and files:")
            for root, dirs, files in os.walk(directory):
                audio_files = [f for f in files if is_audio_file(Path(root) / f)]
                if audio_files:
                    print(f"\n{root}:")
                    audio_files.sort(key=str.lower)
                    for i, f in enumerate(audio_files, 1):
                        print(f"  {i:2d}. {f}")
        else:
            fix_timestamps_recursive(directory, verbose)
            print(f"\nTimestamp fix completed successfully!")
            print("Your audio files should now play in alphabetical order on your Shockz OpenSwim Pro.")
            
    except KeyboardInterrupt:
        print("\nOperation interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 