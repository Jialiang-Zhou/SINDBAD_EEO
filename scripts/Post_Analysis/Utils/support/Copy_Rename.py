import shutil
import os
import numpy as np
import pandas as pd

def copy_and_rename_file(src, dst_dir, new_name):
    # Ensure the destination directory exists
    if not os.path.exists(dst_dir):
        os.makedirs(dst_dir)
    # Construct the full path for the new file
    dst = os.path.join(dst_dir, new_name)
    # Copy the file to the new location with the new name
    shutil.copy(src, dst)

def read_sce_lastbest(file_path):
    with open(file_path, 'r') as file:
        line = file.readline().strip()  # read file
        values = list(map(float, line.split()))  # convert to float
    return values

def modify_values(values, loc, new_value):
    values[loc] = new_value  # modify values
    return values

def write_sce_lastbest(file_path, values):
    # Scientific
    formatted_values = [f"{value:.15E}" for value in values]
    
    # write values
    with open(file_path, 'w') as file:
        file.write("    " + "    ".join(formatted_values) + "\n")