# -*- coding: utf-8 -*-
"""
Created on Tue Sep  9 10:16:33 2025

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



pth="C:\\Users\\MattCust\\Desktop\\Fluorocheque\\laminate"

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



"""
#Only for special occasions
#run splitter function to split videos down to frames
for vid in vids:
    splitter(vid)

"""








###############################################################################
#                                                                             #
#                                      Part 2                                 #
#                                                                             #
###############################################################################



#modify path to get jpgs
path= pth + "/**/*.jpg"
#glob.glob(str(path , recursive=True))
print(path)

#run glob on path to create list of jpegs
pics =glob2.glob(str(path), recursive=True)

#print thelist so we can see it
print(pics)




#pic = 'C:/Users/MattCust/Desktop/Fluorocheque/Sugar\\A0001 25-09-10 13-16-58-opencv\\frame0-00-00.00.jpg'







#load in the die fiducial
die = cv2.imread("C:\\Users\\MattCust\\Desktop\\Fluorocheque\\fiducial pics\\die fiducial.png")
#die = cv2.cvtColor(die, cv2.COLOR_BGR2GRAY)

#thresholding and black and whiting the image
#die = cv2.cvtColor(die, cv2.COLOR_BGR2GRAY)

#ret,key = cv2.threshold(key,230,250,cv2.THRESH_BINARY)
#plt.imshow(die, cmap='hot', interpolation='nearest')

#creat blank DF
trans_init = pd.DataFrame(columns=['path', 'median', 'avg','q1_mean', 'q1_light','q2_mean' , 'q2_light','q3_mean' , 'q3_light','q4_mean' , 'q4_light'])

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
        Right = Left + width*0.55
        Bottom = Top + height*0.6
        Right= int(Right)
        Bottom= int(Bottom)
    
    crop = strip[Top:Bottom, Left:Right]
    crop = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    #plt.imshow(crop, cmap='Greys', interpolation='nearest')
    
    mean_strip= crop.mean()
    count_light= (crop > 80).sum()
    
    c_h, c_w = crop.shape
   
    #create quadrant plots and extract mean values
    Q1 = crop[0:int(c_h/4), 0:c_w]
    #plt.imshow(Q1, cmap='Greys', interpolation='nearest')
    q1_mean = Q1.mean()
    q1_light = (Q1 > 80).sum()
    
    Q2 = crop[int(c_h/4):int(c_h/4)*2, 0:c_w]
    #plt.imshow(Q2, cmap='Greys', interpolation='nearest')
    q2_mean = Q2.mean()
    q2_light = (Q2 > 80).sum()
    
    Q3 = crop[int(c_h/4)*2:int(c_h/4)*3, 0:c_w]
    #plt.imshow(Q3, cmap='Greys', interpolation='nearest')
    q3_mean = Q3.mean()
    q3_light = (Q3 > 80).sum()
    
    Q4 = crop[int(c_h/4)*3:int(c_h), 0:c_w]
    #plt.imshow(Q4, cmap='Greys', interpolation='nearest')
    q4_mean = Q4.mean()
    q4_light = (Q4 > 80).sum()
    

    temp= pd.DataFrame({'path': pic, 'avg':mean_strip, 'count':count_light,
                       'q1_mean': q1_mean , 'q1_light': float(q1_light),
                       'q2_mean':q2_mean , 'q2_light':float(q2_light),
                       'q3_mean':q3_mean , 'q3_light':float(q3_light),
                       'q4_mean':q4_mean , 'q4_light':float(q4_light)},
                       index=[count])
   
    trans_init  = pd.concat([trans_init, temp])
    count += 1




###############################################################################
#                                                                             #
#                                      Part 3                                 #
#                                                                             #
###############################################################################





trans_init.head(5)


#extract sample id from lookup 
trans_init['Conc'] = trans_init['path'].str.extract('(...mg)000')
trans_init['Conc'].unique()
trans_init['Conc'] = trans_init['Conc'].str.replace("-", ".")
trans_init['Conc'] = trans_init['Conc'].str.replace("e\\", "")
trans_init['Conc'] = trans_init['Conc'].str.replace("\\", "")



trans_init['strip'] = trans_init['path'].str.extract('(...mg000.)')
trans_init['strip'].unique()
trans_init['strip'] = trans_init['strip'].str.replace("-", ".")
trans_init['strip'] = trans_init['strip'].str.replace("e\\", "")
trans_init['strip'] = trans_init['strip'].str.replace("\\", "")







trans_init['frame'] = trans_init['path'].str.extract('frame(..........)')
trans_init['inc1'] = trans_init['frame'].str.extract('0-00-(..)')
trans_init['inc2'] = trans_init['frame'].str.extract('0-00-...(..)')

trans_init['inc1'] = trans_init['inc1'].astype(int)
trans_init['inc2'] = trans_init['inc2'].astype(int)
trans_init['inc2'] = trans_init['inc2']/100

trans_init['inc1'] = trans_init['inc1']+ trans_init['inc2'] 





ggplot(trans_init)+\
geom_point(aes(x='inc1',y='avg'), colour="Red")+\
facet_wrap('strip')


ggplot(trans_init)+\
geom_point(aes(x='inc1',y='count'), colour="blue")+\
facet_wrap('strip')





#filter df to creat a blank one
ti1 = trans_init[trans_init['inc1'] < 0]
ti1['indx'] = ""

#create list of tests
strips= trans_init['strip'].unique()

diff= 4

for strip in strips:
    print(strip)
    tmp=trans_init[trans_init['strip']==strip]    
    tmp['count_shift'] = tmp['count'] - tmp['count'].shift(diff)
    tmp['avg_shift'] = tmp['avg'] - tmp['avg'].shift(diff)

    a= tmp['count_shift'].min()
    b= tmp['avg_shift'].min()

    switch_a= tmp['frame'].loc[tmp['count_shift'] == a]
    switch_b= tmp['frame'].loc[tmp['avg_shift'] == b]

    big = switch_a.str.extract('0-00-(..)')
    smol = switch_a.str.extract('0-00-...(..)')

    big = int(big.iloc[0,0])
    smol =  int(smol.iloc[0,0])
    smol =smol/100

    value = big + smol

    tmp = tmp[tmp['inc1'] >= value] 
    
    #create a sub lits of inc1, then sub loop assigning a generic index 
    tmp= tmp.reset_index(drop=True)
    tmp['indx'] = tmp.index
     
    
    ti1  = pd.concat([ti1, tmp])


ti1 = ti1[ti1['indx'] <=500]



del(a,b,Bottom, c_h,c_w)

del(count,count_light,crop,die)

del(diff,FN,height,Left)

del(mean_strip, method, path, pic,pics)

del(pth, Q1, q1_light, q1_mean, Q2)

del(q2_light, q2_mean, Q3, q3_light, q3_mean)

del(Q4, q4_light, q4_mean, Right)

del(SAVING_FRAMES_PER_SECOND, strip, strips)

del(switch_a,switch_b, temp, tmp, Top)

del(value, vids, width)

del(big, smol, vid)

###############################################################################
#                                                                             #
#                                      Part 4                                 #
#                                                                             #
###############################################################################








ggplot(ti1)+\
geom_point(aes(x='inc1',y='avg'), colour="Black")+\
    geom_point(aes(x='inc1',y='q1_mean'), colour="Blue")+\
        geom_point(aes(x='inc1',y='q2_mean'), colour="Red")+\
            geom_point(aes(x='inc1',y='q3_mean'), colour="Green")+\
                geom_point(aes(x='inc1',y='q4_mean'), colour="Yellow")+\
                facet_wrap('strip')




ggplot(ti1)+\
geom_point(aes(x='inc1',y='count'), colour="Black")+\
                facet_wrap('strip')


ggplot(ti1)+\
    geom_point(aes(x='inc1',y='q1_light'), colour="Blue")+\
        geom_point(aes(x='inc1',y='q2_light'), colour="Red")+\
            geom_point(aes(x='inc1',y='q3_light'), colour="Green")+\
                geom_point(aes(x='inc1',y='q4_light'), colour="Yellow")+\
                facet_wrap('strip', scales='free')





###############################################################################
#                                                                             #
#                                      Part 5                                 #
#                                                                             #
###############################################################################


strips= ti1['strip'].unique()

ti2 = ti1[ti1['strip']== "MILF"]

for strip in strips:
    temp=ti1[ti1['strip']==strip]
    
    minimum = temp['q1_light'].min()
    maximum = temp['q1_light'].max()
    diff = maximum - minimum
    temp['q1_light'] = ((temp['q1_light']-minimum)/diff)*100
   
    minimum = temp['q2_light'].min()
    maximum = temp['q2_light'].max()
    diff = maximum - minimum
    temp['q2_light'] = ((temp['q2_light']-minimum)/diff)*100
    
    minimum = temp['q3_light'].min()
    maximum = temp['q3_light'].max()
    diff = maximum - minimum
    temp['q3_light'] = ((temp['q3_light']-minimum)/diff)*100
    
    minimum = temp['q4_light'].min()
    maximum = temp['q4_light'].max()
    diff = maximum - minimum
    temp['q4_light'] = ((temp['q4_light']-minimum)/diff)*100



    ti2  = pd.concat([ti2, temp])


del (temp, minimum, maximum, diff, strips, strip )




ggplot(ti2)+\
geom_point(aes(x='inc1',y='count'), colour="Black")+\
                facet_wrap('strip')


ggplot(ti2)+\
    geom_point(aes(x='inc1',y='q1_light'), colour="Blue")+\
        geom_point(aes(x='inc1',y='q2_light'), colour="Red")+\
            geom_point(aes(x='inc1',y='q3_light'), colour="Green")+\
                geom_point(aes(x='inc1',y='q4_light'), colour="Yellow")+\
                facet_wrap('strip', scales='free')



ggplot(ti1)+\
    geom_point(aes(x='inc1',y='q1_light'), colour="Blue")+\
        geom_point(aes(x='inc1',y='q2_light'), colour="Red")+\
            geom_point(aes(x='inc1',y='q3_light'), colour="Green")+\
                geom_point(aes(x='inc1',y='q4_light'), colour="Yellow")+\
                facet_wrap('strip', scales='free')


ggplot(ti1)+geom_point(aes(x='inc1',y='q3_light', colour='strip'))

ggplot(ti1)+geom_point(aes(x='inc1',y='q4_light', colour='strip'))




###############################################################################
#                                                                             #
#                                      Part 6                                 #
#                                                                             #
###############################################################################"


"""
strips= ti1['strip'].unique()
stats = pd.DataFrame(columns=['strip', 'Max_4', 'avg','q1_mean', 'q1_light','q2_mean' , 'q2_light','q3_mean' , 'q3_light','q4_mean' , 'q4_light'])
stats.head(2)
"""



summary = ti1.groupby(['Conc', 'indx'], as_index=False).agg(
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

summary['cv_all'] = summary['SD_all'] / summary['avg_all'] *100
summary['cv_q1'] = summary['SD_q1'] / summary['avg_q1'] *100
summary['cv_q2'] = summary['SD_q2'] / summary['avg_q2'] *100
summary['cv_q3'] = summary['SD_q3'] / summary['avg_q3'] *100
summary['cv_q4'] = summary['SD_q4'] / summary['avg_q4'] *100
summary['avg_all'] = summary['avg_all'] /4

summary

summary['indx'] = summary['indx'].astype(int)






ggplot(summary)+\
    geom_point(aes(x='indx',y='avg_q1'), colour="Blue")+\
        geom_point(aes(x='indx',y='avg_q2'), colour="Red")+\
            geom_point(aes(x='indx',y='avg_q3'), colour="Green")+\
                geom_point(aes(x='indx',y='avg_q4'), colour="Yellow")+\
                    geom_point(aes(x='indx',y='avg_all'), colour="Black")+\
                        facet_wrap('Conc')


    
ggplot(summary)+\
    geom_point(aes(x='indx',y='avg_q4', colour='Conc'))
 
ggplot(summary)+\
    geom_point(aes(x='indx',y='avg_q3', colour='Conc'))
  
ggplot(summary)+\
    geom_point(aes(x='indx',y='avg_all', colour='Conc'))
  
                
    

###############################################################################
#                                                                             #
#                                      Part 6                                 #
#                                                                             #
###############################################################################"


"""
strips= ti1['strip'].unique()
stats = pd.DataFrame(columns=['strip', 'Max_4', 'avg','q1_mean', 'q1_light','q2_mean' , 'q2_light','q3_mean' , 'q3_light','q4_mean' , 'q4_light'])
stats.head(2)
"""



summary = ti2.groupby(['Conc', 'indx'], as_index=False).agg(
    avg_q1 = ('q1_light','mean'),
    SD_q1 = ('q1_light','std'),
    avg_q2 = ('q2_light','mean'),
    SD_q2 = ('q2_light','std'),
    avg_q3 = ('q3_light','mean'),
    SD_q3 = ('q3_light','std'),
    avg_q4 = ('q4_light','mean'),
    SD_q4 = ('q4_light','std'),
    )


summary['cv_q1'] = summary['SD_q1'] / summary['avg_q1'] *100
summary['cv_q2'] = summary['SD_q2'] / summary['avg_q2'] *100
summary['cv_q3'] = summary['SD_q3'] / summary['avg_q3'] *100
summary['cv_q4'] = summary['SD_q4'] / summary['avg_q4'] *100


summary

summary['indx'] = summary['indx'].astype(int)

ggplot(summary)+\
    geom_point(aes(x='indx',y='avg_q1'), colour="Blue")+\
        geom_point(aes(x='indx',y='avg_q2'), colour="Red")+\
            geom_point(aes(x='indx',y='avg_q3'), colour="Green")+\
                geom_point(aes(x='indx',y='avg_q4'), colour="Yellow")+\
                        facet_wrap('Conc')


    
ggplot(summary)+\
    geom_point(aes(x='indx',y='avg_q4', colour='Conc'))
 
ggplot(summary)+\
    geom_point(aes(x='indx',y='avg_q3', colour='Conc'))
  
     
    
ggplot(summary)+\
    geom_point(aes(x='indx',y='cv_q4', colour='Conc'))+\
        xlim(0,500)
 
ggplot(summary)+\
    geom_point(aes(x='indx',y='cv_q3', colour='Conc'))+\
        xlim(0,500)
  
 
ggplot(summary)+\
    geom_point(aes(x='indx',y='cv_all', colour='Conc'))
  
         
    
###############################################################################
#                                                                             #
#                                      Part 8                                 #
#                                                                             #
###############################################################################"


ids = ti1['strip'].unique()
ids

arbit = ti1[ti1['strip']== '5mg0003']



import imageio
"""
def make_frame(t):  
    tmp=arbit[arbit['indx']<= t]
    ex= tmp['indx']
    why = tmp['q1_light']
    plot = plt.scatter(ex, why)
    return plot


thing = make_frame(20)   
    

time_array = arbit['indx'].unique()
frames = []

for t in time_array:
    fig = make_frame(t)
    fig.canvas.draw()
    frames.append(np.array(fig.canvas.renderer._renderer))

# Save GIF
imageio.mimsave('my_animation.gif',   # output gif
                frames,      # array of input frames
                loop = 4,    # optional: loops on the final gif
                fps=5)       # optional: frames per second    
    

"""



import gif
from random import randint
from matplotlib import pyplot as plt

arbit = ti1[ti1['strip']== '5mg0003']


distance = 500
# (Optional) Set the dots per inch resolution to 300
gif.options.matplotlib["dpi"] = 300



# Decorate a plot function with @gif.frame
@gif.frame
def plot(i):
    tmp=arbit[arbit['indx']<= i]
    ex= tmp['indx']
    why = tmp['q4_light']
    plt.scatter(ex, why)
    plt.xlim((0, 500))
    plt.ylim((10000, 35000))


# Construct "frames"
frames = [plot(i) for i in range(distance)]

# Save "frames" to gif with a specified duration (milliseconds) between each frame
gif.save(frames, 'reagent.gif', duration=50)

 

###############################################################################
#                                                                             #
#                                      Part 8.5                                 #
#                                                                             #
###############################################################################"




from PIL import Image, ImageSequence

filename = "C:\\Users\\MattCust\\Desktop\\Fluorocheque\\reagent.gif"
new_width = 576
new_height = 768

with Image.open(filename) as im:
    frames = []
    for frame in ImageSequence.Iterator(im):
        frame = frame.resize((new_width, new_height))
        frames.append(frame)
    print(f"length of freames {len(frames)}")
    frames[0].save("C:\\Users\\MattCust\\Desktop\\Fluorocheque\\reagent_small.gif", save_all=True, append_images=frames[1:])




    
###############################################################################
#                                                                             #
#                                      Part 9                                 #
#                                                                             #
###############################################################################"



import glob
import contextlib
from PIL import Image

# filepaths
fp_in = "C:/Users/MattCust/Desktop/Fluorocheque/vid/*.jpg"
fp_out = "C:/Users/MattCust/Desktop/Fluorocheque/vid.gif"

pics =glob2.glob(str(fp_in), recursive=True)


# use exit stack to automatically close opened images
with contextlib.ExitStack() as stack:
    # lazily load images
    imgs = (stack.enter_context(Image.open(f))
            for f in sorted(glob.glob(fp_in)))
    # extract  first image from iterator
    img = next(imgs)
    # https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html#gif
    img.save(fp=fp_out, format='GIF', append_images=imgs,
             save_all=True, duration=50, loop=0)
    
    
      
###############################################################################
#                                                                             #
#                                      Part 10                                #
#                                                                             #
###############################################################################"

  









