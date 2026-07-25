#Processing pipeline for collection of images into a single mosaic converted into geotiff with pyramids
#batch mode to process multiple sets of multiple thin sections based on a root input and a predefined
#directory structure
import sys
import imagej
import scyjava
import pyvips
import ast
import time
import os
import shutil
import tomllib
import requests

# setup for telegram notification
TOKEN = "8740882023:AAEJ4p0xpcK6FpjrAKnYOg394najxpHd_Nw"
CHATID = "130663429"

start_time = time.perf_counter()
scyjava.config.add_option('-Xmx48g')  # give the JVM 32g Memory
ij = imagej.init(r"D:\fiji-latest-win64-jdk\Fiji")
print(f"ImageJ instance initiated in {time.perf_counter() - start_time} seconds")

#####USER INPUTS#######
# get directory and file info of target images
inputroot = r"\\SKARN\DigitalSlide\FromPiStage"
outdir = r"D:\Image Processing\DigitalSlideOut"
archive = r"\\SKARN\DigitalSlide\Archive"
PX_SCALE = {"2x": 885, "5x": 2235}  # this may need revising if capture parameters change
#######################

imagescreated = 0
directories = os.listdir(inputroot)  # figure out the list of thin sections to process

# Thin sectionID level iteration
for directory in directories:
    # figure out how many sets there are for the thin section (ie illumination and objective combos
    batches = [f for f in os.listdir(os.path.join(inputroot, directory)) if
               os.path.isdir(os.path.join(inputroot, directory, f))]
    # iterate through each set of images and stitch together
    for batch in batches:
        #import stitch.toml for parameters
        with open(os.path.join(inputroot, directory, batch, "stitch.toml"), "rb") as file:
            acqparams = tomllib.load(file)
        name = f"{batch}_{{ii}}.jpg"  # this needs to construct the structure of the tiles, where {{ii}} is the number
        pixelres = PX_SCALE[acqparams['objective']]
        gridsizex = int(acqparams['xsteps'])
        gridsizey = int(acqparams['ysteps'])

        # setup imagej plugin call
        plugin = "Grid/Collection stitching"
        args = {
            'type': '[Grid: column-by-column]',
            'order': '[Up & Left]',
            'grid_size_x': gridsizex,
            'grid_size_y': gridsizey,
            'tile_overlap': 27,
            'first_file_index_i': 1000,
            'directory': os.path.join(inputroot, directory, batch),
            'file_names': name,
            'output_textfile_name': 'TileConfiguration.txt',
            'fusion_method': '[Linear Blending]',
            'regression_threshold': 0.20,
            'max/avg_displacement_threshold': 3.50,
            'absolute_displacement_threshold': 4.50,
            'compute_overlap computation_parameters': '[Save memory (but be slower)]',
            'image_output': '[Fuse and display]'
        }
        # run image stitching
        ij.py.run_plugin(plugin, args)
        print(ij.getApp().getInfo(True))
        ij.IJ.run("RGB Color")  # composite channels to RGB type
        print(ij.getApp().getInfo(True))
        ij.WindowManager.getImage('Fused (RGB)').setTitle(f"{batch}")  # rename to batch ID
        ij.WindowManager.getImage('Fused').close()  # cleanup windows not needed
        print(ij.getApp().getInfo(True))

    if len(batches) > 1:
        print("Stacking images")
        # stack images ready for alignment
        ij.IJ.run("Images to Stack", "use")
        print("Images Stacked")

        # align images
        alignplugin = "Linear Stack Alignment with SIFT"
        alignargs = {
            'initial_gaussian_blur': 1.40,
            'steps_per_scale_octave': 3,
            'minimum_image_size': 64,
            'maximum_image_size': 1024,
            'feature_descriptor_size': 4,
            'feature_descriptor_orientation_bins': 8,
            'closest/next_closest_ratio': 0.85,
            'maximal_alignment_error': 25,
            'inlier_ratio': 0.05,
            'expected_transformation': 'Affine interpolate'
        }
        print("Aligning Stack")
        ij.py.run_plugin(alignplugin, alignargs)
        ij.IJ.run("Stack to Images")
        ij.WindowManager.getImage('Stack').close()  # cleanup unused image
        print("Images unpacked")
    # convert to geotiff
    print("Save as Geotiff")
    imagelist = ast.literal_eval(str(ij.WindowManager.getImageTitles()))
    for image in imagelist:
        parray = ij.py.from_java(ij.WindowManager.getImage(image))
        im = pyvips.Image.new_from_array(parray)
        #im = im.crop(1700, 700, 34000, 22500) # this needs to be set dynamically if 5x gets used
        im.tiffsave(f"{outdir}/{image}.tif",
                    pyramid=True,
                    compression='JPEG',
                    xres=pixelres,
                    yres=pixelres,
                    resunit=0,
                    tile_width=256,
                    tile_height=256)

        print(f"{image} saved")
        imagescreated = imagescreated + 1
    ij.py.run_macro('run("Fresh Start");') #attempt to free up resources
    #move source tiles to archive
    shutil.move(os.path.join(inputroot, directory), os.path.join(archive, directory))

print(f"{imagescreated} images saved in {time.perf_counter() - start_time} seconds")
send_url = (f"https://api.telegram.org/bot{TOKEN}/sendMessage?chat_id={CHATID}&text=Processing finished on"
            f" {imagescreated} batches in {(time.perf_counter() - start_time)/60} minutes")
r=requests.get(send_url)
print("message sent by bot")
ij.dispose()
sys.exit()
