#!/bin/bash

# Define the path to the folder
folder_path=.

# Loop over each file in the folder
for old_file in "$folder_path"/*
do
    # Get the base name of the file
    filename=$(basename "$old_file")

    # Define the new file name
    new_file="D2$filename"

    # Rename the file
    mv "$old_file" "$folder_path/$new_file"
done