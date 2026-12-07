# -*- coding: utf-8 -*-
"""
Romy Thomas

This is the analysis script for FRET-CFP-YFP
"""


# Background correction single channel

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

rawdata_Acceptor = "C:/Users/romyt/Documents/rthomas_local_server/FRET/VisiView/2022/2022-06-01/CS15/RawData_Acceptor_channel.csv"
rawdata_Donor = "C:/Users/romyt/Documents/rthomas_local_server/FRET/VisiView/2022/2022-06-01/CS15/RawData_Donor_channel.csv"
rawdata_Acceptordir = "C:/Users/romyt/Documents/rthomas_local_server/FRET/VisiView/2022/2022-06-01/CS15/RawData_direct_excitation.csv"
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
writer = pd.ExcelWriter("C:/Users/romyt/Documents/rthomas_local_server/FRET/VisiView/2022/2022-06-01/CS15/corrected_FRET_analysis.xlsx", engine='xlsxwriter')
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


for i in range(len3-1):
    Acceptordir["BgCorr_Acceptordir"+str(i+1)] = Acceptordir.iloc[:,i+1] - Acceptordir.iloc[:,0]
    
for j in range(len3):
    Acceptordir = Acceptordir.drop([Acceptordir.columns[0]], axis = "columns")

Acceptordir.to_excel(writer, sheet_name = "Bgcorr_Acceptordir", index = False) 


len4 = len(Acceptor.columns)

#create dictionary of correction factors for bleedthrough
correction_factors_Donor = {"mTq2": 1.27}

#correct for bleedthrough
for i in range(len4+1): 
    Acceptor["Bleedthrough_Acceptor"+str(i-1)] = Acceptor.iloc[:,i-1] - (correction_factors_Donor["mTq2"]*Donor.iloc[:,i-1])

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
