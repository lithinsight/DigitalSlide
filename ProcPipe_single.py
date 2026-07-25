#Processing pipeline for collection of images into a single mosaic converted into geotiff with pyramids

import imagej
import scyjava
import pyvips
import ast
import time
import os
import random

start_time = time.perf_counter()
scyjava.config.add_option('-Xmx32g') #give the JVM 32g Memory
ij = imagej.init(r"D:\fiji-latest-win64-jdk\Fiji")
print(f"ImageJ instance initiated in {time.perf_counter() - start_time} seconds")
#get directory and file info of target images
#####USER INPUTS#######
directory =r"\\SKARN\DigitalSlide\FromPiStage\Test2"  # directory for plugin, work out how to do it from a root to do more than one set in a run
basenames = ['Test2_XPL_2x_{ii}.jpg','Test2_PPL_2x_{ii}.jpg']  #when doing batch mode these need to be created procedurally
outdir =  r"D:\Image Processing\DigitalSlideOut"
pixelres = 903  #these need to be confirmed
gridsizex = 12  #see if we can pull this from the capture log
gridsizey = 10



#results = []
#setup imagej plugin call
plugin = "Grid/Collection stitching"

#run image stitching

for name in basenames:
    args = {
        'type': '[Grid: column-by-column]',
        'order': '[Up & Left]',
        'grid_size_x': gridsizex,
        'grid_size_y': gridsizey,
        'tile_overlap': 27,
        'first_file_index_i': 1000,
        'directory': directory,
        'file_names': name,
        'output_textfile_name': 'TileConfiguration.txt',
        'fusion_method': '[Linear Blending]',
        'regression_threshold': 0.30,
        'max/avg_displacement_threshold': 2.50,
        'absolute_displacement_threshold': 3.50,
        'compute_overlap computation_parameters': '[Save memory (but be slower)]',
        'image_output': '[Fuse and display]'
    }
    ij.py.run_plugin(plugin, args)
    print(ij.getApp().getInfo(True))
    ij.IJ.run("RGB Color")
    print(ij.getApp().getInfo(True))
    nameparts = name.split('_')
    ij.WindowManager.getImage('Fused (RGB)').setTitle(f"{nameparts[0]}_{nameparts[1]}_{nameparts[2]}")
    ij.WindowManager.getImage('Fused').close() #cleanup windows not needed
    print(ij.getApp().getInfo(True))

print("Stacking images")
#stack images ready for alignment
ij.IJ.run("Images to Stack", "use")
print("Images Stacked")


#align images
alignplugin ="Linear Stack Alignment with SIFT"
alignargs = {
    'initial_gaussian_blur':1.60,
    'steps_per_scale_octave':3,
    'minimum_image_size':64,
    'maximum_image_size':1024,
    'feature_descriptor_size':4,
    'feature_descriptor_orientation_bins':8,
    'closest/next_closest_ratio':0.92,
    'maximal_alignment_error':25,
    'inlier_ratio':0.05,
    'expected_transformation':'Affine interpolate'
}
print("Aligning Stack")
ij.py.run_plugin(alignplugin, alignargs)
#crop? this may need some testing to see if there is a consistent 'safe' trim we can do
ij.IJ.run("Stack to Images")
ij.WindowManager.getImage('Stack').close() #cleanup unused image
print("Images unpacked")
#convert to geotiff
print("Save as Geotiff")
imagelist = ast.literal_eval(str(ij.WindowManager.getImageTitles()))
for image in imagelist:
    parray = ij.py.from_java(ij.WindowManager.getImage(image))
    #tempname = f"{random.randrange(1000,1999,1)}_temp.jpg"
    #ij.IJ.saveAs(ij.WindowManager.getImage(image),'Jpeg',tempname)
    #time.sleep(10)
    im = pyvips.Image.new_from_array(parray)
    im = im.crop(1700,700,34000,22500)
    im.tiffsave(f"{outdir}/{image}.tif",
               pyramid=True, compression='JPEG',
                xres=pixelres, yres=pixelres, resunit=0,
              tile_width=256, tile_height=256)
    #os.remove(tempname)
    print(f"{image} saved")

print(f"{len(basenames)} images saved in {time.perf_counter() - start_time} seconds")