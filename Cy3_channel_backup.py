# -*- coding: utf-8 -*-
"""
Created on Wed Mar  8 13:48:36 2023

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
import tifffile
from PIL import Image

from matplotlib import pyplot as plt
import multipagetiff as mtif


"""
fdjdfg

"""
# Import image stack file
Path = askdirectory(title='Select Folder') # shows dialog box and returns the path 

# Create subdirectories for every image file (=CS1, CS2,..)
name_subdirectory = "CS"


os.chdir(Path)   # Changes working directory to given path

get_zip_name = []

#os.chdir(Path)   # Changes working directory to given path
for file in glob.glob("*.zip"): # Get directory of ROIs
    get_zip_name.append(file)
     
tif_list = []

for file in glob.glob("*.tif"): # Lists all tif-files
    tif_list.append(file)

for i in range(len(tif_list)): # Creates subdirectories for every tif-file
    path_subdirectory = Path + "/" + "CS" + str(i+1)
    subdirectory = os.mkdir(path_subdirectory)
    
subdirectory_list = [f.name for f in os.scandir(Path) if f.is_dir()]  # Lists all files and subdirectories in Path
    
for i in range(len(tif_list)): # Loop over all subdirectories/different tif-files
    subdirectory_current = Path + "/" + subdirectory_list[i]
    subdirectory_change = os.chdir(Path + "/" + subdirectory_list[i])
    stack = mtif.read_stack(Path + "/" + tif_list[i])

    pages = stack.pages # Is numpy array of all images in stack
    shape = pages.shape # Is a list; first number gives number of images in stack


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
            value_ls = []
            for item in index_ls:
                value_ls.append(list2[item])
                return(min(value_ls),max(value_ls))

    # Translate ROI coordinates into coordniates of images and extract mean intensity values 
        
    for roi_num in range(len(get_zip_name)): 
        base_filename = get_zip_name[roi_num]
     
        roi_path = os.path.join(Path, base_filename)
    
        roi = read_roi_zip(roi_path) #import roi set (is an ordered, nested dictionary)
    
        x_coord = [] #list with x-coordinates from all regions of ordered roi dictionary
        y_coord = [] #list with y-coordinates from all regions of ordered roi dictionary 
        for regions, coordinates in roi.items(): #extract x and y coordinates of all regions and add each to lists for x and y-coordinates
            x_coord.append(coordinates.get("x"))
            y_coord.append(coordinates.get("y"))
       
        df = pd.DataFrame(np.zeros((len(pages), len(x_coord))))  # dataframe with all mean values of one region per column (which complies with .csv of ImageJ)
    
        img_num, rows, cols = shape # shape is number of cols and rows of image (size of image)
    
    
        for i in range(len(x_coord)): # loop over number of regions
        # get min and max values for current roi to speed up subsequent loops    
            global_min_x = min(x_coord[i])
            global_max_x = max(x_coord[i])
            global_min_y = min(y_coord[i])
            global_max_y = max(y_coord[i])
            region_coords = []
        
            for j in range(cols):
            # go to next loop item if j is outside [global_min,global_max]
                if j < global_min_x or global_max_x < j:
                    continue
        
                for k in range(rows):
                # go to next loop item if k is outside [global_min,global_max]
                    if k < global_min_y or global_max_y < k:
                        continue
                    else:
                    # use help function to determine min and max of current
                    # row and column, to see if the current point is inside 
                    # of our region
                    # if so, add to our coordinate list
                        min_x, max_x = auxil_funct(y_coord[i], x_coord[i], k)
                        min_y, max_y = auxil_funct(x_coord[i], y_coord[i], j)
                        if min_x == "empty" or max_x == "empty" or min_y == "empty" or max_y == "empty":
                            continue     
                        elif min_x <= j <= max_x and min_y <= k <= max_y:
                            region_coords.append((k,j))
        
            # Loop over all images in directory
            for num_image in range(len(pages)): 
            # reset intensity values when looking into new image
                int_values = [] 
                img = stack[num_image]
           
            # retrieve intensity for all points inside our region
                for idx in region_coords:
                    x,y = idx
                    int_values.append(img[x][y])
                
            # calculate mean of intensity for current image
                mean_int = (sum(int_values)/len(int_values))          
            # save the mean to our dataframe which stores information of 
            # all ROI's and images (columns = ROI's, rows = Image)
                df.iloc[num_image][i] = mean_int # updates dataframe with the mean value
            
                    
            df.to_csv(subdirectory_current + "/" + "RawData.csv", index=False) # Saves dataframe as csv current subdirectory

           
    
        """
        Corrections
        """ 
        rawdata_fluorescence_channel = subdirectory_current + "/" + "RawData.csv"
    
        fluorescence = pd.read_csv(rawdata_fluorescence_channel)
    
        # Create time column 
        float_time_entry = 0.1 # time interval in sec
        time = []
             
        for i in range(len(fluorescence)):
            time.append(i*float_time_entry)
                         
        fluorescence.insert(0, "Time (s)", time)
    
        # Create a Pandas Excel writer using XlsxWriter as the engine.
        writer = pd.ExcelWriter(subdirectory_current  + "/" + "corrected_data.xlsx", engine='xlsxwriter')
    
        # Write each dataframe to a different worksheet.
        fluorescence.to_excel(writer, sheet_name = "RawData", index = False)
    
        #Background correction
    
        len1 = len(fluorescence.columns)-1 #number of cols raw data
        
        for i in range(len1):
            fluorescence["BgCorr_data"+str(i)] = fluorescence.iloc[:,i+1] - fluorescence.iloc[:,1]
        
            
        for j in range(len1+1):
            fluorescence = fluorescence.drop([fluorescence.columns[1]], axis = "columns")
          
        fluorescence.to_excel(writer, sheet_name = "Bgcorr_data", index = False)  
       
        # Close the Pandas Excel writer and output the Excel file.
        writer.save()
        #roi_path_new = roi_path + "/"
        #shutil.move(roi_path, subdirectory_current)
        
"""
Move and delete files not needed anymore
"""
        
src_path_list = []     
dst_path_list = []
   
for i in range(len(get_zip_name)):
    dst_path_list.append(Path + "/" + subdirectory_list[i])
    src_path_list.append(Path + "/" + get_zip_name[i])
    
for j in range(len(src_path_list)):
    shutil.move(src_path_list[j], dst_path_list[j])

for k in range(len(tif_list)):
    os.remove(Path + "/" + tif_list[k])



























