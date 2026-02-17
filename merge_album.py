import os
import glob
from pydub import AudioSegment

# take all the subfolder in a parent folder and merge them into one mp3 file

# Define the path to the parent folder
folder1 =  '/Users/Doron/Downloads/Music/Merge'

# Get a list of all subfolders in folder1
subfolders = [f.path for f in os.scandir(folder1) if f.is_dir()]

# Loop over each subfolder
for subfolder in subfolders:

    #if not os.path.basename(subfolder).startswith("Journey"):
    #    continue


     # Define the path to the resulting mp3 file
    merged_file_path = os.path.join(folder1, os.path.basename(subfolder) + '.mp3')

    # If the resulting mp3 file already exists, skip this subfolder
    if os.path.exists(merged_file_path):
        continue

    print (subfolder)
    # Get a list of all mp3 files in the subfolder, sorted in alphabetical order
    mp3_files = sorted(glob.glob(os.path.join(subfolder, '*.mp3')))

    # Convert each mp3 file to an audio segment and append them to a list
    audio_segments = [AudioSegment.from_mp3(mp3_file) for mp3_file in mp3_files]

    # Concatenate all audio segments in the list
    concatenated_audio = sum(audio_segments, AudioSegment.empty())

    # Export the concatenated audio segment to a new mp3 file named after the subfolder
    concatenated_audio.export(os.path.join(folder1, os.path.basename(subfolder) + '.mp3'), format='mp3')