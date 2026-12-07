# -*- coding: utf-8 -*-
"""
Created on Thu Oct 14 11:24:50 2021

@author: romyt
"""

import matplotlib.image as mpimg 
import os
import os.path
from read_roi import read_roi_zip
import pandas as pd
import numpy as np
from tkinter.filedialog import askdirectory
import glob, os
import shutil

# Choose directory
Path = askdirectory(title='Select Folder') # shows dialog box and return the path 

Directory = Path + "/Cy3_channel/"

# Get directory of ROIs
get_zip_name = []

os.chdir(Path)
for file in glob.glob("*.zip"):
    get_zip_name.append(file)
    
base_filename = get_zip_name[0]
 
roi_path = os.path.join(Path, base_filename)

roi = dict(sorted(read_roi_zip(roi_path).items())) #import roi set and sort by name (is an ordered, nested dictionary)

def auxil_funct (list1, list2, value):
    """ 
    Takes two lists of interrelated coordinates as an input and one value.
    Searches the first list and saves the indices at which the value appears.
    Then returns the min and max values of the second list at the 
    respective indices.
    """
    index_ls = []
    for index, item in enumerate(list1):
        if item == value:
            index_ls.append(index)
    if len(index_ls) == 0:
        return ("empty","empty")
                   
    else:
        value_ls = [list2[item] for item in index_ls]
        return(min(value_ls),max(value_ls))

file_list = os.listdir(Directory) # Creates a list with all file names in directory
sorted_files = sorted(file_list)

if sorted_files[1] != "Image_0.tif":
    for i in range(len(sorted_files)-1):
        i += 1
        old_name_img = Directory + sorted_files[i]
        new_name_img = Directory + "Image_" + str(i-1) + ".tif"
        os.rename(old_name_img, new_name_img)

x_coord = [] #list with x-coordinates from all regions of ordered roi dictionary
y_coord = [] #list with y-coordinates from all regions of ordered roi dictionary 
for regions, coordinates in roi.items(): #extract x and y coordinates of all regions and add each to lists for x and y-coordinates
    x_coord.append(coordinates.get("x"))
    y_coord.append(coordinates.get("y"))

# dataframe with all mean values of one region per column
df = pd.DataFrame(np.zeros((len(file_list), len(x_coord)))) 

# take only one image as the others are of same shape
rows, cols = (mpimg.imread(Directory + "Image_0.tif")).shape  

for i in range(len(x_coord)): # loop over number of regions
    global_min_x = min(x_coord[i])
    global_max_x = max(x_coord[i])
    global_min_y = min(y_coord[i])
    global_max_y = max(y_coord[i])
    region_coords = []
    
    for j in range(cols):
        if j < global_min_x or global_max_x < j:
            continue
    
        for k in range(rows):
            if k < global_min_y or global_max_y < k:
                continue
            else:
                min_x, max_x = auxil_funct(y_coord[i], x_coord[i], k)
                min_y, max_y = auxil_funct(x_coord[i], y_coord[i], j)
                if min_x == "empty" or max_x == "empty" or min_y == "empty" or max_y == "empty":
                    continue     
                elif min_x <= j <= max_x and min_y <= k <= max_y:
                    region_coords.append((k,j))

    for num_image in range(len(sorted_files)-1): 
        int_values = [] 
        img = mpimg.imread(Directory + "Image_" + str(num_image) + ".tif")   
        for idx in region_coords:
            x, y = idx
            int_values.append(img[x][y])
        
        mean_int = np.sum(np.array(int_values, dtype=np.float64)) / len(int_values)  # Fix for overflow error
        df.loc[num_image, i] = mean_int  # Fix for chained assignment error

        
df.to_csv(Path  + "/" + "RawData_Cy3_channel.csv", index=False)

"""
Corrections
"""
rawdata_fluorescence_channel = Path  + "/" + "RawData_Cy3_channel.csv"
fluorescence = pd.read_csv(rawdata_fluorescence_channel)

# Create time column 
float_time_entry = 0.1 # time interval in sec
time = [i * float_time_entry for i in range(len(fluorescence))]
fluorescence.insert(0, "Time (s)", time)

# Create a Pandas Excel writer using XlsxWriter as the engine.
writer = pd.ExcelWriter(Path  + "/" + "corrected_Cy3channel.xlsx", engine='xlsxwriter')

# Write each dataframe to a different worksheet.
fluorescence.to_excel(writer, sheet_name = "RawData_Cy3_channel", index = False)

# Background correction
len1 = len(fluorescence.columns)-1 
    
for i in range(len1):
    fluorescence[f"BgCorr_Cy3channel{i}"] = fluorescence.iloc[:,i+1] - fluorescence.iloc[:,1]
    
for j in range(len1+1):
    fluorescence = fluorescence.drop([fluorescence.columns[1]], axis="columns")
    
fluorescence.to_excel(writer, sheet_name = "Bgcorr_Cy3channel", index = False)  
   
# Close the Pandas Excel writer and output the Excel file.
writer.close()

# Delete single Images after analysis
shutil.rmtree(Directory)
