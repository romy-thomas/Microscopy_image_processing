# -*- coding: utf-8 -*-
"""
Romy Thomas

This is the analysis script for FRET-CFP-YFP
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

# Get directory of ROIs

get_zip_name = []

os.chdir(Path)
for file in glob.glob("*.zip"):
    get_zip_name.append(file)
    
base_filename = get_zip_name[0]
 
roi_path = os.path.join(Path, base_filename)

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
    if len(index_ls) == 0:
        return ("empty","empty")  
    else:
        value_ls = []
        for item in index_ls:
            value_ls.append(list2[item])
        return(min(value_ls),max(value_ls))
    
x_coord = [] #list with x-coordinates from all regions of ordered roi dictionary
y_coord = [] #list with y-coordinates from all regions of ordered roi dictionary 
for regions, coordinates in roi.items(): #extract x and y coordinates of all regions and add each to lists for x and y-coordinates
    x_coord.append(coordinates.get("x"))
    y_coord.append(coordinates.get("y"))


    
"""
Donor channel
"""

Directory_donor = Path + "/Single_Images/Donor/"




file_list_don = os.listdir(Directory_donor) # Creates a list with all file names in directory

if file_list_don[0] != "Image_0.tif":
    for i in range(len(file_list_don)):
        old_name_img_don = Directory_donor + file_list_don[i]
        new_name_img_don = Directory_donor + "Image_" + str(i) + ".tif"
        os.rename(old_name_img_don, new_name_img_don)



# dataframe with all mean values of one region per column (which complies with .csv of ImageJ)
df_don = pd.DataFrame(np.zeros((len(file_list_don), len(x_coord)))) 

 
# take only one image as the others are of same shape
rows, cols = (mpimg.imread(Directory_donor + "Image_0.tif")).shape  


for i in range(len(x_coord)): # loop over number of regions
    # get min and max values for current roi to speed up subsequent loops    
    global_min_x = min(x_coord[i])
    global_max_x = max(x_coord[i])
    global_min_y = min(y_coord[i])
    global_max_y = max(y_coord[i])
    region_coords_don = []
    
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
                    region_coords_don.append((k,j))
   
    # Loop over all images in directory
    for num_image in range(len(file_list_don)): 
        # reset intensity values when looking into new image
        int_values_don = [] 
        img = mpimg.imread(Directory_donor + "Image_" + str(num_image) + ".tif")   
        # retrieve intensity for all points inside our region
        for idx in region_coords_don:
            x,y = idx
            int_values_don.append(img[x][y])
        # calculate mean of intensity for current image
        mean_int_don = (sum(int_values_don)/len(int_values_don))          
        # save the mean to our dataframe which stores information of 
        # all ROI's and images (columns = ROI's, rows = Image)
        df_don.iloc[num_image][i] = mean_int_don #updates dataframe with the mean value
        
              
df_don.to_csv(Path + "/" + "RawData_Donor_channel.csv", index=False)

# Make .zip out of single images

zip_name_don = Directory_donor
directory_name_don = Directory_donor

# Create 'path\to\zip_file.zip'
shutil.make_archive(zip_name_don, 'zip', directory_name_don)

"""
Acceptor channel
"""

Directory_acceptor = Path + "/Single_Images/Acceptor/"

file_list_acc = os.listdir(Directory_acceptor) # Creates a list with all file names in directory

if file_list_acc[0] != "Image_0.tif":
    for i in range(len(file_list_acc)):
        old_name_img_acc = Directory_acceptor + file_list_acc[i]
        new_name_img_acc = Directory_acceptor + "Image_" + str(i) + ".tif"
        os.rename(old_name_img_acc, new_name_img_acc)

# dataframe with all mean values of one region per column (which complies with .csv of ImageJ)
df_acc = pd.DataFrame(np.zeros((len(file_list_acc), len(x_coord)))) 

 
# take only one image as the others are of same shape
rows, cols = (mpimg.imread(Directory_acceptor + "Image_0.tif")).shape  


for i in range(len(x_coord)): # loop over number of regions
    # get min and max values for current roi to speed up subsequent loops    
    global_min_x = min(x_coord[i])
    global_max_x = max(x_coord[i])
    global_min_y = min(y_coord[i])
    global_max_y = max(y_coord[i])
    region_coords_acc = []
    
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
                    region_coords_acc.append((k,j))
   
    # Loop over all images in directory
    for num_image in range(len(file_list_acc)): 
        # reset intensity values when looking into new image
        int_values_acc = [] 
        img = mpimg.imread(Directory_acceptor + "Image_" + str(num_image) + ".tif")   
        # retrieve intensity for all points inside our region
        for idx in region_coords_acc:
            x,y = idx
            int_values_acc.append(img[x][y])
        # calculate mean of intensity for current image
        mean_int_acc = (sum(int_values_acc)/len(int_values_acc))          
        # save the mean to our dataframe which stores information of 
        # all ROI's and images (columns = ROI's, rows = Image)
        df_acc.iloc[num_image][i] = mean_int_acc #updates dataframe with the mean value
        
              
df_acc.to_csv(Path + "/" + "RawData_Acceptor_channel.csv", index=False)

# Delete single Images after analysis

shutil.rmtree(Path + "/Single_Images")

'''
# Make .zip out of single images

zip_name_acc = Directory_acceptor
directory_name_acc = Directory_acceptor

# Create 'path\to\zip_file.zip'
shutil.make_archive(zip_name_acc, 'zip', directory_name_acc)
'''

"""
Corrections
"""

# Background correction single channel

rawdata_Acceptor = Path + "/RawData_Acceptor_channel.csv"
rawdata_Donor = Path + "/RawData_Donor_channel.csv"
rawdata_Acceptordir = Path + "/RawData_direct_excitation.csv"
Acceptor = pd.read_csv(rawdata_Acceptor)
Donor = pd.read_csv(rawdata_Donor)
Acceptordir = pd.read_csv(rawdata_Acceptordir)

# Create time column     
float_time_entry = 5 # time interval in sec
time = []
         
for i in range(len(Acceptor)):
    time.append(i*float_time_entry)
                     
Acceptor.insert(0, "Time (s)", time)
Donor.insert(0, "Time (s)", time)

# Create a Pandas Excel writer using XlsxWriter as the engine.
writer = pd.ExcelWriter(Path + "/corrected_FRET_analysis.xlsx", engine='xlsxwriter')
# Write each dataframe to a different worksheet.
Acceptor.to_excel(writer, sheet_name = "RawData_Acceptor_channel", index = False)
Donor.to_excel(writer, sheet_name = "RawData_Donor_channel", index = False)
Acceptordir.to_excel(writer, sheet_name = "RawData_Acceptordir", index = False)

len1 = len(Acceptor.columns)-1 #number of cols raw data
len2 = len(Donor.columns)-1
len3 = len(Acceptordir.columns)

#background correction for both channels
if len1 == len2:    
    for i in range(len1):
        Acceptor["BgCorr_Acceptor"+str(i)] = Acceptor.iloc[:,i+1] - Acceptor.iloc[:,1]
        Donor["BgCorr_Donor"+str(i)] = Donor.iloc[:,i+1] - Donor.iloc[:,1]
        
        
    for j in range(len1+1):
        Acceptor = Acceptor.drop([Acceptor.columns[1]], axis = "columns")
        Donor = Donor.drop([Donor.columns[1]], axis = "columns")
        
else:
    print("Amount of cells in both channels is not the same")
    
Acceptor.to_excel(writer, sheet_name = "Bgcorr_Acceptor", index = False)  
Donor.to_excel(writer, sheet_name = "Bgcorr_Donor", index = False)  


len4 = len(Acceptor.columns)

#create dictionary of correction factors for bleedthrough
correction_factors_Donor = {"mTq2": 1.3, "ECFP": 1.3, "mCerul": 1.27, "mClov3": 0.12}

#correct for bleedthrough
for i in range(len4+1): 
    Acceptor["Bleedthrough_Acceptor"+str(i-1)] = Acceptor.iloc[:,i-1] - (correction_factors_Donor["mClov3"]*Donor.iloc[:,i-1])

for j in range(len4+1):
    Acceptor = Acceptor.drop([Acceptor.columns[1]], axis = "columns")
    
Acceptor.to_excel(writer, sheet_name = "Bleedthroughcorr_Acceptor", index = False)

#ratio Acceptor/Donor
for i in range(len4+1):
    Acceptor["Cell_" +str(i-1)] = Acceptor.iloc[:,i-1]/Donor.iloc[:,i-1]    

for j in range(len4+1):
    Acceptor = Acceptor.drop([Acceptor.columns[1]], axis = "columns")

Acceptor.to_excel(writer, sheet_name = "Ratio_Acceptor_Donor", index = False)

   
# Close the Pandas Excel writer and output the Excel file.
writer.save()
