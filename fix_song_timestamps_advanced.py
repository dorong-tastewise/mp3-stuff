#!/usr/bin/env python3
"""
Fix Song Timestamps for Shockz OpenSwim Pro - Advanced Version

This script adjusts both modification and creation timestamps of audio files 
to match their alphabetical order. Uses the touch command to attempt to change
creation times as well, which some devices prioritize for sorting.

Usage:
    python fix_song_timestamps_advanced.py [directory]
"""

import os
import sys
import subprocess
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

def set_file_times_advanced(file_path, target_time, verbose=True):
    """
    Set both modification and creation times using multiple methods.
    
    Args:
        file_path: Path to the file
        target_time: datetime object for the target time
        verbose: Whether to print progress
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Method 1: Use os.utime for modification time
        timestamp = target_time.timestamp()
        os.utime(file_path, (timestamp, timestamp))
        
        # Method 2: Try to set creation time using touch command
        # Format time for touch command (YYYYMMDDHHMM.SS)
        time_str = target_time.strftime("%Y%m%d%H%M.%S")
        
        # Use touch -t to set both access and modification time
        subprocess.run(['touch', '-t', time_str, str(file_path)], 
                      check=True, capture_output=True)
        
        # Method 3: Try to set creation time specifically (macOS)
        # This uses touch with -A flag to set access time relative to modification time
        subprocess.run(['touch', '-A', '01', str(file_path)], 
                      capture_output=True)
        
        if verbose:
            print(f"  ✓ Set times for: {file_path.name}")
        return True
        
    except subprocess.CalledProcessError as e:
        if verbose:
            print(f"  ⚠ Warning: Could not set creation time for {file_path.name}: {e}")
        return True  # Still return True as modification time was set
    except Exception as e:
        if verbose:
            print(f"  ✗ Error setting times for {file_path.name}: {e}")
        return False

def fix_timestamps_in_directory_advanced(directory_path, base_time=None, verbose=True):
    """
    Fix timestamps for audio files in a single directory using advanced methods.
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
    success_count = 0
    
    for i, audio_file in enumerate(audio_files):
        if verbose:
            print(f"  {i+1:2d}. {audio_file.name} -> {current_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        if set_file_times_advanced(audio_file, current_time, verbose=False):
            success_count += 1
        
        # Increment time by 1 minute for next file
        current_time += timedelta(minutes=1)
    
    if verbose:
        print(f"  Successfully processed {success_count}/{len(audio_files)} files")
    
    return current_time

def copy_and_replace_method(directory_path, verbose=True):
    """
    Alternative method: Copy files with new names to get new creation times,
    then replace originals. This is more reliable for changing creation times.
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
    
    # Sort files alphabetically
    audio_files.sort(key=lambda x: x.name.lower())
    
    print(f"\nUsing copy-and-replace method for {len(audio_files)} files in: {directory_path}")
    
    base_time = datetime.now()
    current_time = base_time
    
    temp_files = []
    
    try:
        # Step 1: Create copies with sequential timing
        for i, audio_file in enumerate(audio_files):
            temp_name = f"temp_{i:03d}_{audio_file.name}"
            temp_path = directory_path / temp_name
            
            if verbose:
                print(f"  {i+1:2d}. Creating temp copy: {temp_name}")
            
            # Copy file content
            import shutil
            shutil.copy2(audio_file, temp_path)
            
            # Set timestamp on temp file
            timestamp = current_time.timestamp()
            os.utime(temp_path, (timestamp, timestamp))
            
            temp_files.append((audio_file, temp_path))
            current_time += timedelta(minutes=1)
        
        # Step 2: Replace originals with temp files
        print("\nReplacing original files...")
        for original_file, temp_file in temp_files:
            if verbose:
                print(f"  Replacing: {original_file.name}")
            
            # Remove original
            original_file.unlink()
            
            # Rename temp to original
            temp_file.rename(original_file)
        
        print(f"✓ Successfully processed {len(audio_files)} files using copy-and-replace method")
        
    except Exception as e:
        print(f"Error during copy-and-replace: {e}")
        # Cleanup temp files if something went wrong
        for _, temp_file in temp_files:
            if temp_file.exists():
                temp_file.unlink()
        raise

def main():
    """Main function with multiple methods."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Fix audio file timestamps (advanced methods)"
    )
    parser.add_argument(
        'directory',
        nargs='?',
        default='.',
        help='Directory containing audio files'
    )
    parser.add_argument(
        '--method',
        choices=['advanced', 'copy-replace'],
        default='advanced',
        help='Method to use: advanced (touch commands) or copy-replace'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be done'
    )
    
    args = parser.parse_args()
    
    directory = Path(args.directory).resolve()
    
    if not directory.exists():
        print(f"Error: Directory does not exist: {directory}")
        sys.exit(1)
    
    if args.dry_run:
        print("DRY RUN MODE")
        audio_files = [f for f in directory.iterdir() 
                      if f.is_file() and is_audio_file(f)]
        audio_files.sort(key=lambda x: x.name.lower())
        print(f"Would process {len(audio_files)} files:")
        for i, f in enumerate(audio_files, 1):
            print(f"  {i:2d}. {f.name}")
        return
    
    if args.method == 'copy-replace':
        print("⚠️  WARNING: Copy-replace method will temporarily duplicate files!")
        response = input(f"This will use copy-replace method in '{directory}'. Continue? (y/N): ")
    else:
        response = input(f"This will modify timestamps in '{directory}'. Continue? (y/N): ")
    
    if response.lower() not in ['y', 'yes']:
        print("Operation cancelled.")
        return
    
    try:
        if args.method == 'copy-replace':
            copy_and_replace_method(directory)
        else:
            fix_timestamps_in_directory_advanced(directory)
        
        print("\n✓ Timestamp fix completed!")
        print("Try your Shockz OpenSwim Pro again to see if the order is correct.")
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 