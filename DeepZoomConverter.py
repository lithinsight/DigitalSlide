import pyvips


filename = "C:\Petrography\XPLaligned.jpg"

image = pyvips.Image.new_from_file(filename)
image.dz
pyvips.Image.