# -*- coding: utf-8 -*-
"""
Created on Thu Sep 18 11:58:01 2025

@author: MattCust
"""


import pandas as pd
import cv2
import numpy as np
import sys
import os
from datetime import timedelta
import glob2
from plotnine import *
from matplotlib import pyplot as plt 
import re
import seaborn as sns


##################################################################################################################
#LOAD IN FILES

BB = pd.read_csv("C:\\Users\\MattCust\\Desktop\\Fluorocheque\\AA_FULL_ASSAY\\New folder\\Analysed breadboard data.csv",engine='python')
FR = pd.read_csv("C:\\Users\\MattCust\\Desktop\\Fluorocheque\\AA_FULL_ASSAY\\Reagent data 4.csv",engine='python')
LN = pd.read_csv("C:\\Users\\MattCust\\Desktop\\Fluorocheque\\AA_FULL_ASSAY\\New folder\\LabNotes 20250917.csv",engine='python')

FR_3 = pd.read_csv("C:\\Users\\MattCust\\Desktop\\Fluorocheque\\AA_FULL_ASSAY\\Reagent data 3.csv",engine='python')

##################################################################################################################
#WRANGLE BREADBORAD
BB.head(2)
BB= BB.drop(BB.columns[0], axis=1)
BB['Test']= BB['lookup'].str.extract('(Test_..)')


##################################################################################################################
#WRANGLE REAGENT FILE
FR.head(2)
FR= FR[['strip','Channel','t25','t50','grad25','grad50']]
FR['Channel']= FR['Channel'].str.extract('C(.)')
FR['strip']= FR['strip'].str.extract('S(..)')
FR['strip']=FR['strip'].astype(int)

#and now thwe new 3 reagent file
FR_3.head(2)
FR_3= FR_3[['strip','Channel','t50','t100','grad50','grad100']]
FR_3['Channel']= FR_3['Channel'].str.extract('C(.)')
FR_3['strip']= FR_3['strip'].str.extract('S(..)')
FR_3['strip']=FR_3['strip'].astype(int)






##################################################################################################################
#WRANGLE LAB NOTES
LN.head(2)
LN.dtypes
LN['Channel']=LN['Channel'].str.extract('CH(.)')

LN=LN[['Test','strip','Reagent', 'Channel']]




##################################################################################################################
#COMBINE FILES
DF = pd.merge(BB, LN, on='Test')
DF.head(2)


DF3= pd.merge(DF, FR_3, on=['strip','Channel'])

DF = pd.merge(DF, FR, on=['strip','Channel'])



##################################################################################################################
#HANDEL NEW ERROS AND WRANGLE

#??





##################################################################################################################
#BASIC COMPARISON PLOTS

x1=DF['grad25']
x2=DF['grad50']

y1=DF['k_time']
y2=DF['R_time']
y3=DF['mcf']
y4=DF['CFG']
y5=DF['inflection']


x3=DF['t25']
x4=DF['t50']




colour= DF['Reagent']


ggplot()+geom_point(aes(x=x1, y=y1, colour=colour))
ggplot()+geom_point(aes(x=x2, y=y1, colour=colour))
ggplot()+geom_point(aes(x=x1, y=y2, colour=colour))
ggplot()+geom_point(aes(x=x2, y=y2, colour=colour))
ggplot()+geom_point(aes(x=x1, y=y3, colour=colour))+ylim(220,500)
ggplot()+geom_point(aes(x=x2, y=y3, colour=colour))+ylim(220,500)
ggplot()+geom_point(aes(x=x1, y=y4, colour=colour))
ggplot()+geom_point(aes(x=x2, y=y4, colour=colour))
ggplot()+geom_point(aes(x=x1, y=y5, colour=colour))
ggplot()+geom_point(aes(x=x2, y=y5, colour=colour))



ggplot()+geom_point(aes(x=x1, y=x2, colour=colour))


ggplot()+geom_point(aes(x=x3, y=y1, colour=colour))
ggplot()+geom_point(aes(x=x3, y=y2, colour=colour))
ggplot()+geom_point(aes(x=x3, y=y3, colour=colour))
ggplot()+geom_point(aes(x=x3, y=y4, colour=colour))
ggplot()+geom_point(aes(x=x3, y=y5, colour=colour))


ggplot()+geom_point(aes(x=x4, y=y1, colour=colour))
ggplot()+geom_point(aes(x=x4, y=y2, colour=colour))
ggplot()+geom_point(aes(x=x4, y=y3, colour=colour))
ggplot()+geom_point(aes(x=x4, y=y4, colour=colour))
ggplot()+geom_point(aes(x=x4, y=y5, colour=colour))




##################################################################################################################
#GROUPYBY AND %CVS

summary= DF.groupby(['Reagent'], as_index=False).agg(
    g25_mean = ('grad25','mean'),
    g25_sd = ('grad25','std'),
    g50_mean = ('grad50','mean'),
    g50_sd = ('grad50','std'),
    k_mean = ('k_time','mean'),
    k_sd = ('k_time','std'),
    r_mean = ('R_time','mean'),
    r_sd = ('R_time','std'),
    cfg_mean = ('CFG','mean'),
    cfg_sd = ('CFG','std'))



summary['cv_g25'] = summary['g25_sd'] / summary['g25_mean'] *100
summary['cv_g50'] = summary['g50_sd'] / summary['g50_mean'] *100
summary['cv_k'] = summary['k_sd'] / summary['k_mean'] *100
summary['cv_r'] = summary['r_sd'] / summary['r_mean'] *100
summary['cv_cfg'] = summary['cfg_sd'] / summary['cfg_mean'] *100



summary

a1=summary['cv_g25']
a2=summary['cv_g50']
b1=summary['cv_k']
b2=summary['cv_r']
b3=summary['cv_cfg']

ggplot()+geom_point(aes(x=a1, y=a2), colour="Red")


ggplot()+geom_point(aes(x=a1, y=b1), colour="Red")+geom_point(aes(x=a1, y=b2),colour="Blue")+geom_point(aes(x=a1, y=b3),colour="Green")


ggplot()+geom_point(aes(x=a2, y=b1), colour="Red")+geom_point(aes(x=a2, y=b2),colour="Blue")+geom_point(aes(x=a2, y=b3),colour="Green")









##################################################################################################################
#re-run above analysis looking at the FR3 DF (DF3)


#BASIC COMPARISON PLOTS
DF3 = DF3[DF3['grad75']<=2]
DF3 = DF3[DF3['grad50']<=20]
DF3 = DF3[DF3['mcf']<=1000]



x1=DF3['grad50']
x2=DF3['grad75']

x3=DF3['t50']
x4=DF3['t75']


y1=DF3['k_time']
y2=DF3['R_time']
y3=DF3['mcf']
y4=DF3['CFG']
y5=DF3['inflection']

colour= DF3['Reagent']


ggplot()+geom_point(aes(x=x1, y=y1, colour=colour))
ggplot()+geom_point(aes(x=x2, y=y1, colour=colour))
ggplot()+geom_point(aes(x=x1, y=y2, colour=colour))
ggplot()+geom_point(aes(x=x2, y=y2, colour=colour))
ggplot()+geom_point(aes(x=x1, y=y3, colour=colour))
ggplot()+geom_point(aes(x=x2, y=y3, colour=colour))
ggplot()+geom_point(aes(x=x1, y=y4, colour=colour))
ggplot()+geom_point(aes(x=x2, y=y4, colour=colour))
ggplot()+geom_point(aes(x=x1, y=y5, colour=colour))
ggplot()+geom_point(aes(x=x2, y=y5, colour=colour))



ggplot()+geom_point(aes(x=x1, y=x2, colour=colour))



ggplot()+geom_point(aes(x=x3, y=y1, colour=colour))
ggplot()+geom_point(aes(x=x3, y=y2, colour=colour))
ggplot()+geom_point(aes(x=x3, y=y3, colour=colour))
ggplot()+geom_point(aes(x=x3, y=y4, colour=colour))
ggplot()+geom_point(aes(x=x3, y=y5, colour=colour))


ggplot()+geom_point(aes(x=x4, y=y1, colour=colour))
ggplot()+geom_point(aes(x=x4, y=y2, colour=colour))
ggplot()+geom_point(aes(x=x4, y=y3, colour=colour))
ggplot()+geom_point(aes(x=x4, y=y4, colour=colour))
ggplot()+geom_point(aes(x=x4, y=y5, colour=colour))





















