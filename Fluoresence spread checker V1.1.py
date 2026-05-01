# -*- coding: utf-8 -*-
"""
Created on Mon Sep 15 11:17:57 2025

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
##################################################################################################################
##################################################################################################################
##################################################################################################################


##################################################################################################################

def format_timedelta(td):
    """Utility function to format timedelta objects in a cool way (e.g 00:00:20.05) 
    omitting microseconds and retaining milliseconds"""
    result = str(td)
    try:
        result, ms = result.split(".")
    except ValueError:
        return (result + ".00").replace(":", "-")
    ms = int(ms)
    ms = round(ms / 1e4)
    return f"{result}.{ms:02}".replace(":", "-")

##################################################################################################################

def get_saving_frames_durations(cap, saving_fps):
    """A function that returns the list of durations where to save the frames"""
    s = []
    # get the clip duration by dividing number of frames by the number of frames per second
    clip_duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
    # use np.arange() to make floating-point steps
    for i in np.arange(0, clip_duration, 1 / saving_fps):
        s.append(i)
    return s

##################################################################################################################

def splitter(video_file):
    filename, _ = os.path.splitext(video_file)
    filename += "-opencv"
    # make a folder by the name of the video file
    if not os.path.isdir(filename):
        os.mkdir(filename)
    # read the video file    
    cap = cv2.VideoCapture(video_file)
    # get the FPS of the video
    fps = cap.get(cv2.CAP_PROP_FPS)
    # if the SAVING_FRAMES_PER_SECOND is above video FPS, then set it to FPS (as maximum)
    saving_frames_per_second = min(fps, SAVING_FRAMES_PER_SECOND)
    # get the list of duration spots to save
    saving_frames_durations = get_saving_frames_durations(cap, saving_frames_per_second)
    # start the loop
    count = 0
    while True:
        is_read, frame = cap.read()
        if not is_read:
            # break out of the loop if there are no frames to read
            break
        # get the duration by dividing the frame count by the FPS
        frame_duration = count / fps
        try:
            # get the earliest duration to save
            closest_duration = saving_frames_durations[0]
        except IndexError:
            # the list is empty, all duration frames were saved
            break
        if frame_duration >= closest_duration:
            # if closest duration is less than or equals the frame duration, 
            # then save the frame
            frame_duration_formatted = format_timedelta(timedelta(seconds=frame_duration))
            cv2.imwrite(os.path.join(filename, f"frame{frame_duration_formatted}.jpg"), frame) 
            # drop the duration spot from the list, since this duration spot is already saved
            try:
                saving_frames_durations.pop(0)
            except IndexError:
                pass
        # increment the frame count
        count += 1

############################################################################################################
#assign method for cuntion to employ to match fid to image
method = cv2.TM_SQDIFF
#create a function 
def matcher (tgt):
    result= cv2.matchTemplate(tgt, die, method)
    mn,_,mnLoc,_ = cv2.minMaxLoc(result)
    MPx,MPy = mnLoc
    trows,tcols = tgt.shape[:2]
    return MPx, MPy,trows , tcols


############################################################################################################
#crate function to extract and do maths then put into a dict
def ex_tractor (tib, desc):
    #extract tibble values
    xcoord = tib[0]
    ycoord = tib[1]
    xdim = tib[3]
    ydim = tib[2]
    return xcoord, ycoord, xdim, ydim



##################################################################################################################
##################################################################################################################
##################################################################################################################
##################################################################################################################
##################################################################################################################

###############################################################################
#                                                                             #
#                                      Part 1                                 #
#                                                                             #
###############################################################################



pth="Z:\\Experiments\\Quick Tests\\20251015 - Futher Fluoro tagged reagent investigations\\Flow videos" 

pth = pth.replace('"', '')
pth = pth.replace("\\", "/")
#Add .RCD.dat and file depth markers to the path to feed into glob
path= pth + "/**/*.avi"
#glob.glob(str(path , recursive=True))
print(path)
vids =glob2.glob(str(path), recursive=True)

#print thelist so we can see it
print(vids)

#set fps
SAVING_FRAMES_PER_SECOND = 25



answer = input("Run video splitter Y/N? ")
#Only for special occasions
#run splitter function to split videos down to frames
if answer == "Y":
    for vid in vids:
        splitter(vid)





###############################################################################
#                                                                             #
#                                      Part 2                                 #
#                                                                             #
###############################################################################



#modify path to get jpgs
path= pth + "/**/*.jpg"
#glob.glob(str(path , recursive=True))
print(path)

#
##
###
####
#####                    Only doing this bit to tray and fix the fiducial delet or comment out when done
###
##
#
path = "Z:\\Experiments\\Quick Tests\\20251015 - Futher Fluoro tagged reagent investigations\\Flow videos\\Reag_G"
path= path + "/**/*.jpg"
#
##
###
####
#####
###
##
#




#run glob on path to create list of jpegs
pics =glob2.glob(str(path), recursive=True)

#print thelist so we can see it
print(pics)

#load in the die fiducial
die = cv2.imread("Z:\\Experiments\\Quick Tests\\20251015 - Futher Fluoro tagged reagent investigations\\Die fiducial\\Fiducial.png")

#die = cv2.cvtColor(die, cv2.COLOR_BGR2GRAY)

#thresholding and black and whiting the image
#die = cv2.cvtColor(die, cv2.COLOR_BGR2GRAY)

#ret,key = cv2.threshold(key,230,250,cv2.THRESH_BINARY)
#plt.imshow(die, cmap='hot', interpolation='nearest')

#creat blank DF
trans_init = pd.DataFrame(columns=['path',  'avg','q1_mean', 'q1_light','q2_mean' , 'q2_light','q3_mean' , 'q3_light','q4_mean' , 'q4_light'])

count = 1

for pic in pics:
    print(pic)
    #get the name of the frame
    FN= (re.findall(r'(frame..........)', pic))
    FN= FN[0]
    
    
    #read in strip image
    strip = cv2.imread(pic)
    #strip = cv2.cvtColor(strip, cv2.COLOR_BGR2GRAY)

    #use an if function, if FN is for first image, run function to find die crop details
    if FN == "frame0-00-00.00":
    #    MPx, MPy,trows , tcols= matcher(strip)    
        Left, Top, height, width = matcher(strip)   
        Left = Left -40
        Top = Top - 50
        Right = Left +225
        Bottom = Top + 350
        Right= int(Right)
        Bottom= int(Bottom)
    
    crop = strip[Top:Bottom, Left:Right]
    crop = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    #plt.imshow(crop, cmap='Greys', interpolation='nearest') #De-comment to print image of die

    
    mean_strip= crop.mean()
    count_light= (crop > 80).sum()
    
    c_h, c_w = crop.shape
   
    #create quadrant plots and extract mean values
    #Q1 Calcs
    Q1 = crop[0:int(c_h/4), 0:c_w]
    #plt.imshow(Q1, cmap='Greys', interpolation='nearest')
    q1_mean = Q1.mean()   
    q1_light = (Q1).sum()
    q1_light = ((Q1 > 80).sum())/q1_light*100
    
    #Q2 Calcs
    Q2 = crop[int(c_h/4):int(c_h/4)*2, 0:c_w]
    #plt.imshow(Q2, cmap='Greys', interpolation='nearest')
    q2_mean = Q2.mean()    
    q2_light = (Q2).sum()
    q2_light = ((Q2 > 80).sum())/q2_light*100
   
    #Q3 Calcs
    Q3 = crop[int(c_h/4)*2:int(c_h/4)*3, 0:c_w]
    #plt.imshow(Q3, cmap='Greys', interpolation='nearest')
    q3_mean = Q3.mean()    
    q3_light = (Q3).sum()
    q3_light = ((Q3 > 80).sum())/q3_light*100
 
    #Q4 Calcs
    Q4 = crop[int(c_h/4)*3:int(c_h), 0:c_w]
    #plt.imshow(Q4, cmap='Greys', interpolation='nearest')
    q4_mean = Q4.mean()    
    q4_light = (Q4).sum()
    q4_light = ((Q4 > 80).sum())/q4_light*100
    
    #Populat ethe df
    temp= pd.DataFrame({'path': pic, 'avg':mean_strip, 'count':count_light,
                       'q1_mean': q1_mean , 'q1_light': float(q1_light),
                       'q2_mean':q2_mean , 'q2_light':float(q2_light),
                       'q3_mean':q3_mean , 'q3_light':float(q3_light),
                       'q4_mean':q4_mean , 'q4_light':float(q4_light)},
                       index=[count])
   
    trans_init  = pd.concat([trans_init, temp])
    count += 1



#set  path
path = "C:\\Users\\MattCust\\Desktop\\Fluorocheque\\AA_FULL_ASSAY"
os.chdir(path)

#Save the data frame as a CSV
trans_init.to_csv('Transcribed reagent spread 1.csv')

###############################################################################
#                                                                             #
#                                      Part 3                                 #
#                                                                             #
###############################################################################


#get test
trans_init['Test'] = trans_init['path'].str.extract('Test_0000(.)')
trans_init['Test'].unique()

#get reagent
trans_init['Reagent'] = trans_init['path'].str.extract('(Reag_.)')
trans_init['Reagent'].unique()

#get channel
trans_init['Channel'] = trans_init['path'].str.extract('(C0.)_Test')
trans_init['Channel'].unique()

#get frame and incrment IDS
trans_init['frame'] = trans_init['path'].str.extract('frame(..........)')
trans_init['inc1'] = trans_init['frame'].str.extract('0-00-(..)')
trans_init['inc2'] = trans_init['frame'].str.extract('0-00-...(..)')

#convert increment IDS to int
trans_init['inc1'] = trans_init['inc1'].astype(int)
trans_init['inc2'] = trans_init['inc2'].astype(int)
trans_init['inc2'] = trans_init['inc2']/100

#combine increment IDs to create time
trans_init['inc1'] = trans_init['inc1']+ trans_init['inc2'] 



#Create a lookup ID 
trans_init['Test']= trans_init['Test'] +"-"+ trans_init['Channel']+"-"+trans_init['Reagent']
#create list from test lookup ID
tests = trans_init['Test'].unique()




#foor loop to indivudally plot LIGHT metrics fro each quadrant
for test in tests:
    temp = trans_init[trans_init['Test']==test]
    x= temp['inc1']
    #y1= temp['avg']
    y2= temp['q1_light']
    y3= temp['q2_light']
    y4= temp['q3_light']
    y5= temp['q4_light']

    #plt.scatter(x,y1, color='black')
    plt.scatter(x,y2, color='green')
    plt.scatter(x,y3, color='yellow')
    plt.scatter(x,y4, color='blue')
    plt.scatter(x,y5, color='red')
    
    plt.title(test)
    plt.show()


trans_init['inc1'] = trans_init['inc1'].astype(int)

#foor loop to indivudally plot MEAN metrics fro each quadrant
for test in tests:
    temp = trans_init[trans_init['Test']==test]
    x= temp['inc1']
    #y1= temp['avg']
    y2= temp['q1_mean']
    y3= temp['q2_mean']
    y4= temp['q3_mean']
    y5= temp['q4_mean']

    #plt.scatter(x,y1, color='black')
    plt.scatter(x,y2, color='green')
    plt.scatter(x,y3, color='yellow')
    plt.scatter(x,y4, color='blue')
    plt.scatter(x,y5, color='red')
    
    plt.title(test)
    plt.show()



#filter df to creat a blank one
ti1 = trans_init[trans_init['inc1'] < 0]
ti1['indx'] = ""

#get rid of nan as a option for test
trans_init = trans_init[trans_init['Test'].notnull()]


###############################################################################
#                                                                             #
#                                      Part 4                                 #
#                                                                             #
###############################################################################

#find the time at which the fluid front corsses the die, and use it to filter the DF so only relevent data is saved.

#create list of tests
tests= trans_init['Test'].unique()
#set baseline diff
diff= 1

for test in tests:
    
    print(test)
    tmp=trans_init[trans_init['Test']==test] # filter to create temp DF
    tmp = tmp[tmp['inc1'] > 2] # Filter inc1 greate than 2
    
    tmp['count_shift'] = tmp['count'] - tmp['count'].shift(diff) #compar COUNT in each frame to count in previous frame (DIFF = 1)
    tmp['avg_shift'] = tmp['avg'] - tmp['avg'].shift(diff) # same but for AVG


    #find the min values count and shift
    a= tmp['count_shift'].min()
    b= tmp['avg_shift'].min()

    #find the frame corresponding to the min values
    switch_a= tmp['frame'].loc[tmp['count_shift'] == a]
    switch_b= tmp['frame'].loc[tmp['avg_shift'] == b]

    #extract the fluid front time
    big = switch_a.str.extract('0-00-(..)')
    smol = switch_a.str.extract('0-00-...(..)')

    #combin the exctracted values into value
    big = int(big.iloc[0,0])
    smol =  int(smol.iloc[0,0])
    smol =smol/100
    value = big + smol

    #Use value to filter the DF
    tmp = tmp[tmp['inc1'] >= value] 
    
    #create a sub lits of inc1, then sub loop assigning a generic index 
    tmp= tmp.reset_index(drop=True)
    tmp['indx'] = tmp.index
     
    #add the filtered DF to the new DF
    ti1  = pd.concat([ti1, tmp])



#Save the data frame as a CSV
ti1.to_csv('Transcribed reagent spread 2.csv')



#Manipulate DF to allow for more favourable plotting
ti1['indx'] = ti1['indx'].astype(int)
ti1 = ti1[ti1['indx'] <=600]

ggplot(ti1)+\
    geom_point(aes(x='inc1',y='q4_mean', colour="Channel"))+\
    facet_wrap('Reagent')


#ggsave("Q4 Mean scatter post filter.png", width=20, height=20, units="cm")







#delete nonsense
del(a,b,Bottom, c_h,c_w)

del(count,count_light,crop,die)

del(diff,FN,height,Left)

del(mean_strip, method, path, pic,pics)

del(pth, Q1, q1_light, q1_mean, Q2)

del(q2_light, q2_mean, Q3, q3_light, q3_mean)

del(Q4, q4_light, q4_mean, Right)

del(SAVING_FRAMES_PER_SECOND, strip)

del(switch_a,switch_b, temp, tmp, Top)

del(value, vids, width)

del(big, smol, vid)




###############################################################################
#                                                                             #
#                                      Part 5                                 #
#                                                                             #
###############################################################################

#create blakn DF
ti2 = ti1[ti1['Test']== "MILF"]

for test in tests:
    temp=ti1[ti1['Test']==test] # create temp df
    
    #find min light value Q1
    #normalise Q! light
    #find max
    #convert Q1 light to %
    #repeat other quads
    
    minimum = temp['q1_light'].min()
    temp['q1_light'] = (temp['q1_light']-minimum)
    maximum = temp['q1_light'].max()    
    temp['q1_light'] = (temp['q1_light']/maximum)*100
    
    minimum = temp['q2_light'].min()
    temp['q2_light'] = (temp['q2_light']-minimum)
    maximum = temp['q2_light'].max()    
    temp['q2_light'] = (temp['q2_light']/maximum)*100
    
    minimum = temp['q3_light'].min()
    temp['q3_light'] = (temp['q3_light']-minimum)
    maximum = temp['q3_light'].max()    
    temp['q3_light'] = (temp['q3_light']/maximum)*100
    
    minimum = temp['q4_light'].min()
    temp['q4_light'] = (temp['q4_light']-minimum)
    maximum = temp['q4_light'].max()    
    temp['q4_light'] = (temp['q4_light']/maximum)*100
    
    ti2  = pd.concat([ti2, temp])

#Save the data frame as a CSV
ti2.to_csv('Transcribed reagent spread 3.csv')


del(tmp, minimum, maximum, diff, strips, strip ,concs, incs, ind, ind0, ind100)
del(temp)

ti2['indx'] = ti2['indx'].astype(int)


ggplot(ti2)+\
    geom_point(aes(x='indx',y='q1_light', colour="Reagent"))


save("Q1 Light count scatter.png", width=20, height=20, units="cm")


ggplot(ti2)+\
    geom_point(aes(x='indx',y='q2_light', colour="Reagent"))


#ggsave("Q2 Light count scatter.png", width=20, height=20, unite="cm")


ggplot(ti2)+\
    geom_point(aes(x='indx',y='q3_light', colour="Reagent"))


#ggsave("Q3 Light count scatter.png", width=20, height=20, units="cm")


ggplot(ti2)+\
    geom_point(aes(x='indx',y='q4_light', colour="Reagent"))


#ggsave("Q4 Light count scatter.png", width=20, height=20, units="cm")



ggplot(ti2)+\
    geom_point(aes(x='indx',y='q1_light'), colour="Blue")+\
        geom_point(aes(x='indx',y='q2_light'), colour="Red")+\
            geom_point(aes(x='indx',y='q3_light'), colour="Green")+\
                geom_point(aes(x='indx',y='q4_light'), colour="Yellow")+\
                    facet_wrap('Reagent')


#ggsave("All Light count scatter.png", width=20, height=20, units="cm")



###############################################################################
#                                                                             #
#                                      Part 6                                 #
#                                                                             #
###############################################################################"


summary_L = ti2.groupby(['Reagent', 'indx'], as_index=False).agg(
    avg_all = ('count','mean'),
    SD_all = ('count','std'),
    avg_q1 = ('q1_light','mean'),
    SD_q1 = ('q1_light','std'),
    avg_q2 = ('q2_light','mean'),
    SD_q2 = ('q2_light','std'),
    avg_q3 = ('q3_light','mean'),
    SD_q3 = ('q3_light','std'),
    avg_q4 = ('q4_light','mean'),
    SD_q4 = ('q4_light','std'),
    )

summary_L['cv_all'] = summary_L['SD_all'] / summary_L['avg_all'] *100
summary_L['cv_q1'] = summary_L['SD_q1'] / summary_L['avg_q1'] *100
summary_L['cv_q2'] = summary_L['SD_q2'] / summary_L['avg_q2'] *100
summary_L['cv_q3'] = summary_L['SD_q3'] / summary_L['avg_q3'] *100
summary_L['cv_q4'] = summary_L['SD_q4'] / summary_L['avg_q4'] *100
summary_L['avg_all'] = summary_L['avg_all'] /4 # why over 4



summary_L['indx'] = summary_L['indx'].astype(int)


#Save the data frame as a CSV
summary_L.to_csv('summary reagent spread L.csv')




ggplot(summary_L)+\
    geom_point(aes(x='indx',y='avg_q1'), colour="Blue")+\
        geom_point(aes(x='indx',y='avg_q2'), colour="Red")+\
            geom_point(aes(x='indx',y='avg_q3'), colour="Green")+\
                geom_point(aes(x='indx',y='avg_q4'), colour="Yellow")+\
                    geom_point(aes(x='indx',y='avg_all'), colour="Black")+\
                        facet_wrap('Reagent')



ggplot(summary_L)+\
    geom_point(aes(x='indx',y='avg_q1'), colour="Blue")+\
        geom_point(aes(x='indx',y='avg_q2'), colour="Red")+\
            geom_point(aes(x='indx',y='avg_q3'), colour="Green")+\
                geom_point(aes(x='indx',y='avg_q4'), colour="Yellow")+\
                        facet_wrap('Reagent')





    
ggplot(summary_L)+\
    geom_point(aes(x='indx',y='avg_q4', colour='Reagent'))
 
ggplot(summary_L)+\
    geom_point(aes(x='indx',y='avg_q3', colour='Reagent'))
  
ggplot(summary_L)+\
    geom_point(aes(x='indx',y='avg_all', colour='Reagent'))
  
                
    
###############################################################################
#                                                                             #
#                                      Part 7                                 #
#                                                                             #
###############################################################################"


summary_M = ti1.groupby(['Reagent', 'indx'], as_index=False).agg(
    avg_all = ('avg','mean'),
    SD_all = ('avg','std'),
    avg_q1 = ('q1_mean','mean'),
    SD_q1 = ('q1_mean','std'),
    avg_q2 = ('q2_mean','mean'),
    SD_q2 = ('q2_mean','std'),
    avg_q3 = ('q3_mean','mean'),
    SD_q3 = ('q3_mean','std'),
    avg_q4 = ('q4_mean','mean'),
    SD_q4 = ('q4_mean','std')
    )

summary_M['cv_all'] = summary_M['SD_all'] / summary_M['avg_all'] *100
summary_M['cv_q1'] = summary_M['SD_q1'] / summary_M['avg_q1'] *100
summary_M['cv_q2'] = summary_M['SD_q2'] / summary_M['avg_q2'] *100
summary_M['cv_q3'] = summary_M['SD_q3'] / summary_M['avg_q3'] *100
summary_M['cv_q4'] = summary_M['SD_q4'] / summary_M['avg_q4'] *100
summary_M['avg_all'] = summary_M['avg_all'] /4

summary_M

summary_M['indx'] = summary_M['indx'].astype(int)



summary_M.to_csv('summary reagent spread M.csv')



ggplot(summary_M)+\
    geom_point(aes(x='indx',y='avg_q1'), colour="Blue")+\
        geom_point(aes(x='indx',y='avg_q2'), colour="Red")+\
            geom_point(aes(x='indx',y='avg_q3'), colour="Green")+\
                geom_point(aes(x='indx',y='avg_q4'), colour="Yellow")+\
                    geom_point(aes(x='indx',y='avg_all'), colour="Black")+\
                        facet_wrap('Reagent')


    
ggplot(summary_M)+geom_point(aes(x='indx',y='avg_q4', colour='Reagent'))
 
ggplot(summary_M)+ geom_point(aes(x='indx',y='avg_q3', colour='Reagent'))
  
ggplot(summary_M)+geom_point(aes(x='indx',y='avg_all', colour='Reagent'))
  
                
###############################################################################
#                                                                             #
#                                      Part 7                                 #
#                                                                             #
###############################################################################"





metrics_4 = pd.DataFrame({'test':[], 'Channel':[], 'Reagent':[],'t25':[], 't50':[],'grad25':[], 'grad50':[]})



PASS = 0
FAIL = 0 


for test in tests:

    
    temp=ti2[ti2['Test']==test]


    x= temp['indx']
    y= temp['q4_light']
    plt.scatter(x,y, color='black')
    plt.title(test)
    #plt.show()
   
    temp1= temp[temp['q4_light']<=25]
    t25 = temp1['indx'].max()
    
    temp2= temp[temp['q4_light']<=50]
    t50 = temp2['indx'].max()
    
    try:
        if t25 ==0:
            grad25 = 25
        else:
            grad25 = (25)/(t25)
    except ZeroDivisionError:
        print(test+'\n Grad 25 error, fail count increased')
        FAIL+=1
        pass  
    
    try:      
        grad50 = (25)/(t50-t25)
    except ZeroDivisionError:
        print(test+'\n Grad 50 error, fail count increased')
        FAIL+=1    
        
    #strip = temp['strip'].unique()
    channel = temp['Channel'].unique()
    reagent = temp['Reagent'].unique()

    temp4 = pd.DataFrame({'test':test, 'Channel':channel, 'Reagent':reagent,
                         't25':t25, 't50':t50,
                         'grad25':grad25, 'grad50':grad50})

    metrics_4  = pd.concat([metrics_4, temp4])

    PASS+=1





print('pass: ' , PASS)
print('fail' ,FAIL)





#set  path
path = "C:\\Users\\MattCust\\Desktop\\Fluorocheque\\AA_FULL_ASSAY"
os.chdir(path)

#Save the data frame as a CSV
metrics_4.to_csv('Reagent data 4.csv')















metrics_3 = pd.DataFrame({'test':[], 'Channel':[], 'Reagent':[],
                     't50':[], 't100':[], 
                     'grad50':[], 'grad75':[]})



PASS = 0
FAIL = 0 


for test in tests:

    
    temp=ti2[ti2['Test']==test]


    x= temp['indx']
    y= temp['q3_light']
    plt.scatter(x,y, color='black')
    plt.title(test)
    plt.show()

    high = temp['q3_light'].max()
   
    temp1= temp[temp['q3_light']<=high*0.5]
    t50 = temp1['indx'].max()
    
    temp2= temp[temp['q3_light']<=high*0.75]
    t75 = temp2['indx'].max()
    
    try:
        if t50 ==0:
            grad50 = 50
        else:
            grad50 = (high*0.5)/(t50)
    except ZeroDivisionError:
        print(test+'\n Grad 50% error, fail count increased')
        FAIL+=1
        pass  
    
    try:      
        grad75= (high)/(t75)
    except ZeroDivisionError:
        print(test+'\n Grad 50 error, fail count increased')
        FAIL+=1    
        
    
    channel = temp['Channel'].unique()
    reagent = temp['Reagent'].unique()

    temp4 = pd.DataFrame({'test':test, 'Channel':channel, 'Reagent':reagent,
                         't50':t25, 't75':t75,
                         'grad50':grad50, 'grad75':grad75})

    metrics_3  = pd.concat([metrics_3, temp4])

    PASS+=1





print('pass: ' , PASS)
print('fail: ' ,FAIL)






#Save the data frame as a CSV
metrics_3.to_csv('Reagent data 3.csv')



   