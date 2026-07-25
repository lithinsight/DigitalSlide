import ast
import os

import imagej
import scyjava
import pyvips

scyjava.config.add_option('-Xmx32g')  # give the JVM 32g Memory
ij = imagej.init(r"D:\fiji-latest-win64-jdk\Fiji")

inputroot = r"D:\Image Processing\Backgrounddata"
outdir = r"D:\Image Processing\Background"

files = os.listdir(inputroot)
i=0
macro = """
#@ String input

IJ.run(imp, "Lab Stack", "");
IJ.run(imp, "Subtract Background...", "rolling=400 create slice");
IJ.run(imp, "Next Slice [>]", "");
IJ.run(imp, "Subtract Background...", "rolling=400 light create slice");
IJ.run(imp, "Next Slice [>]", "");
IJ.run(imp, "Subtract Background...", "rolling=400 create slice");
IJ.run("Stack to Images", "");
IJ.run("Close All", "");

"""
for file in files:
    print(f"Working on {file}")
    a = ij.IJ.openImage(os.path.join(inputroot, file))
    ij.IJ.run(a,"Lab Stack", "")
    ij.IJ.run("Subtract Background...", "rolling=400 create slice")
    ij.IJ.run("Next Slice [>]", "")
    ij.IJ.run("Subtract Background...", "rolling=400 light create slice")
    ij.IJ.run("Next Slice [>]", "")
    ij.IJ.run("Subtract Background...", "rolling=400 create slice")

    parray = ij.py.from_java(ij.WindowManager.getCurrentImage())
    im = pyvips.Image.new_from_array(parray)
    im.tiffsave(f"{outdir}/background_{i}.tif")
    i = i+1
    ij.IJ.run("Close All", "")
