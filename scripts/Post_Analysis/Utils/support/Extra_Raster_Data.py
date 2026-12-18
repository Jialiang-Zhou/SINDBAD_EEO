### This function is used to extra data from raster files
#%%
import rasterio

# %%
def extract_raster_value(tif_path, lon, lat):
     with rasterio.open(tif_path) as dataset:
         row, col = dataset.index(lon, lat)
         if (0 <= row < dataset.height) and (0 <= col < dataset.width):
             raster_value = dataset.read(1)[row, col] / 10000
             return raster_value
         else:
             raise ValueError("The provided coordinates are out of the raster bounds.")

# %%
