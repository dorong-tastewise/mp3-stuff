import os
import glob

# Define the directory
dir_path = '/Users/Doron/Downloads/Music/From Mac 2009'

# Get a list of all files in the directory
files = glob.glob(os.path.join(dir_path, '*'))

# Loop over all files
for file_path in files:
    # Get the base name of the file
    base_name = os.path.basename(file_path)

    # Remove the '[' and ']' characters from the base name
    new_base_name = base_name.replace('[', '(').replace(']', ')')

    # If the base name has changed, rename the file
    if base_name != new_base_name:
        new_file_path = os.path.join(dir_path, new_base_name)
        os.rename(file_path, new_file_path)