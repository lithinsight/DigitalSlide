import os
print("importing pyvips")
import pyvips

print("start")
# get directory and file info of target images
inputroot = r"D:\Image Processing\DigitalSlideOut\ConvertPyr"
outdir = r"D:\Image Processing\DigitalSlideOut"
archive = r"\\SKARN\DigitalSlide\Archive"
PX_SCALE = {"2x": 885, "5x": 2235}  # this may need revising if capture parameters change
pixelres = 885
print(os.listdir(inputroot))

for files in os.listdir(inputroot):
    print(f"loading {files}")
    img = pyvips.Image.new_from_file(os.path.join(inputroot, files))
    #img = img.crop(6496, 2240, 32320, 21120)
    print(f"Saving {files}")
    img.tiffsave(f"{outdir}/{files}",
                pyramid=True,
                compression='JPEG',
                xres=pixelres,
                yres=pixelres,
                resunit=0,
                tile_width=256,
                tile_height=256
                 )
    '''
    outfile = files.split(".")[0]
    img.write_to_file(f"{outdir}/{outfile}.jpg",)
    '''