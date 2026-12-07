# -*- coding: utf-8 -*-
"""
Romy Thomas

This is the analysis script for single colour
"""


# Background correction single channel

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

rawdata_fluorescence_channel = "C:/Users/romyt/Desktop/test/Neuer Ordner/RawData_Cy3_channel.csv"

fluorescence = pd.read_csv(rawdata_fluorescence_channel)

# Create time column 
float_time_entry = 0.1 # time interval in sec
time = []
         
for i in range(len(fluorescence)):
    time.append(i*float_time_entry)
                     
fluorescence.insert(0, "Time (s)", time)

# Create a Pandas Excel writer using XlsxWriter as the engine.
writer = pd.ExcelWriter("C:/Users/romyt/Desktop/test/Neuer Ordner/corrected_Cy3channel.xlsx", engine='xlsxwriter')
# Write each dataframe to a different worksheet.
fluorescence.to_excel(writer, sheet_name = "RawData_Cy3_channel", index = False)





len1 = len(fluorescence.columns)-1 #number of cols raw data


#background correction
    
for i in range(len1):
    fluorescence["BgCorr_Cy3channel"+str(i)] = fluorescence.iloc[:,i+1] - fluorescence.iloc[:,1]
    
        
for j in range(len1+1):
    fluorescence = fluorescence.drop([fluorescence.columns[1]], axis = "columns")
   

    
fluorescence.to_excel(writer, sheet_name = "Bgcorr_Cy3channel", index = False)  

      
# Close the Pandas Excel writer and output the Excel file.
writer.save()
