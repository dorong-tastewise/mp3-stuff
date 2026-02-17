import os
import glob
import subprocess
from pydub import AudioSegment

# Define the path to the parent folder
folder1 = '/Users/Doron/Downloads/Music/599 - Progressive Rock - Steven Wilson (UK) - Discography 2008.2016 - by Atit Ordep/160/Studio'

# Get a list of all subfolders in folder1
subfolders = [f.path for f in os.scandir(folder1) if f.is_dir()]

# Loop over each subfolder
for subfolder in subfolders:
    

    # Trim the subfolder name to 15 characters
    trimmed_subfolder_name = os.path.basename(subfolder)[:50]

     # Define the path to the resulting mp3 file
    mp3_file_path = os.path.join(folder1, trimmed_subfolder_name + '.mp3')


    # If the resulting mp3 file already exists, skip this subfolder
    if os.path.exists(mp3_file_path):
        continue

    print(subfolder)

    # Get a list of all mp3 files in the subfolder, sorted in alphabetical order
    mp3_files = sorted(glob.glob(os.path.join(subfolder, '*.mp3')))

    if not mp3_files:
        continue

    # Convert each mp3 file to an audio segment and append them to a list
    audio_segments = [AudioSegment.from_mp3(mp3_file) for mp3_file in mp3_files]

       # Get the bitrate of the first mp3 file using ffmpeg
    result = subprocess.run(['ffmpeg', '-i', mp3_files[0]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    lines = result.stdout.decode('utf-8').split('\n')
    bitrate_line = [line for line in lines if 'Audio:' in line][0]
    bitrate = bitrate_line.split(',')[4].strip()

    # Concatenate all audio segments in the list
    concatenated_audio = sum(audio_segments, AudioSegment.empty())

   
   

    # Export the concatenated audio segment to a new mp3 file named after the subfolder, using the original bitrate
    concatenated_audio.export(mp3_file_path, format='mp3', bitrate="160000")