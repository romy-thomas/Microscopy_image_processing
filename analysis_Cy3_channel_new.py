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

# Loop over all subdirectories "CS"

list_dir = [f.name for f in os.scandir(Path) if f.is_dir()]

for i in list_dir:
    cs_path = Path + "/" + i + "/"
    cs_path_single = cs_path + "Cy3_channel/"
    os.chdir(cs_path)

    # Get directory of ROIs
    
    get_zip_name = []
    
    os.chdir(cs_path)
    for file in glob.glob("*.zip"):
        get_zip_name.append(file)
        
    base_filename = get_zip_name[0]
     
    roi_path = os.path.join(cs_path, base_filename)
    
    roi = read_roi_zip(roi_path) #import roi set (is an ordered, nested dictionary)
    
    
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
        # print(index_ls, item)
        if len(index_ls) == 0:
            return ("empty","empty")
        #print(index_ls)    
                   
        else:
            value_ls = []
            for item in index_ls:
                value_ls.append(list2[item])
            return(min(value_ls),max(value_ls))
    
    
    file_list = os.listdir(cs_path_single) # Creates a list with all file names in directory
    
    if file_list[0] != "Image_0.tif":
        for i in range(len(file_list)):
            old_name_img = cs_path_single + file_list[i]
            new_name_img = cs_path_single + "Image_" + str(i) + ".tif"
            os.rename(old_name_img, new_name_img)
    
    x_coord = [] #list with x-coordinates from all regions of ordered roi dictionary
    y_coord = [] #list with y-coordinates from all regions of ordered roi dictionary 
    for regions, coordinates in roi.items(): #extract x and y coordinates of all regions and add each to lists for x and y-coordinates
        x_coord.append(coordinates.get("x"))
        y_coord.append(coordinates.get("y"))
    
    # dataframe with all mean values of one region per column (which complies with .csv of ImageJ)
    df = pd.DataFrame(np.zeros((len(file_list), len(x_coord)))) 
    
     
    # take only one image as the others are of same shape
    rows, cols = (mpimg.imread(cs_path_single + "Image_0.tif")).shape  
    
    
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
        for num_image in range(len(file_list)): 
            # reset intensity values when looking into new image
            int_values = [] 
            img = mpimg.imread(cs_path_single + "Image_" + str(num_image) + ".tif")   
            # retrieve intensity for all points inside our region
            for idx in region_coords:
                x,y = idx
                int_values.append(img[x][y])
            # calculate mean of intensity for current image
            mean_int = (sum(int_values)/len(int_values))          
            # save the mean to our dataframe which stores information of 
            # all ROI's and images (columns = ROI's, rows = Image)
            df.iloc[num_image][i] = mean_int #updates dataframe with the mean value
            
                  
    df.to_csv(cs_path  + "/" + "RawData_Cy3_channel.csv", index=False)
    
    """
    Corrections
    """
    rawdata_fluorescence_channel = cs_path  + "/" + "RawData_Cy3_channel.csv"
    
    fluorescence = pd.read_csv(rawdata_fluorescence_channel)
    
    # Create time column 
    float_time_entry = 0.1 # time interval in sec
    time = []
             
    for i in range(len(fluorescence)):
        time.append(i*float_time_entry)
                         
    fluorescence.insert(0, "Time (s)", time)
    
    # Create a Pandas Excel writer using XlsxWriter as the engine.
    writer = pd.ExcelWriter(cs_path  + "/" + "corrected_Cy3channel.xlsx", engine='xlsxwriter')
    
    # Write each dataframe to a different worksheet.
    fluorescence.to_excel(writer, sheet_name = "RawData_Cy3_channel", index = False)
    
    #Background correction
    
    len1 = len(fluorescence.columns)-1 #number of cols raw data
        
    for i in range(len1):
        fluorescence["BgCorr_Cy3channel"+str(i)] = fluorescence.iloc[:,i+1] - fluorescence.iloc[:,1]
        
            
    for j in range(len1+1):
        fluorescence = fluorescence.drop([fluorescence.columns[1]], axis = "columns")
          
    fluorescence.to_excel(writer, sheet_name = "Bgcorr_Cy3channel", index = False)  
       
    # Close the Pandas Excel writer and output the Excel file.
    writer.close()
    
    # Delete single Images after analysis
    
    shutil.rmtree(cs_path_single)
    
    '''
    # Make .zip out of single images
    
    zip_name = Directory
    directory_name = Directory
    
    # Create 'path\to\zip_file.zip'
    shutil.make_archive(zip_name, 'zip', directory_name)
    '''
