import os
import glob
import subprocess
from pydub import AudioSegment

# Define the path to the parent folder
folder1 = '/Users/Doron/Downloads/Music/from swimp3/Test'

# Get a list of all subfolders in folder1
subfolders = [f.path for f in os.scandir(folder1) if f.is_dir()]

# Loop over each subfolder
for subfolder in subfolders:
    # Get a list of all mp3 files in the subfolder, sorted in alphabetical order
    mp3_files = sorted(glob.glob(os.path.join(subfolder, '*.mp3')))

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
    concatenated_audio.export(os.path.join(folder1, os.path.basename(subfolder) + '.mp3'), format='mp3', bitrate=bitrate)