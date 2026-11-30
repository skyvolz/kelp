#%%
# Import packages
from pathlib import Path
import os

import numpy as np
import pandas as pd
import xarray as xr
import matplotlib.pyplot as plt

#%%
#Set directories
scripts_dir = Path(__file__).resolve().parent
project_dir = scripts_dir.parent
data_dir = project_dir / "Data"
scratch_dir = project_dir / "Scratch"
os.chdir(scratch_dir) #change working directory to write to scratch file

#%%
#Read in data URL: HYCOM GOFS 3.1 analysis (GLBy0.08, expt 93.0), accessed over OPeNDAP
url = "http://tds.hycom.org/thredds/dodsC/GLBy0.08/expt_93.0/ts3z"
ds = xr.open_dataset(
    url, 
    drop_variables="tau",
    chunks=None #set xarray to lazy load the dataset
)

#%%
#ds["time"] = pd.to_datetime("2000-01-01") + pd.to_timedelta(ds["time"].values, unit="h")
print(ds.time.values[[0, -1]])

#%%
#Set boundaries for CA EEZ: N, S, W, E in HYCOM's 0-360 convention
N, S, W, E = 42.0, 30.5, 230.0, 243.5

#%%
#subset to surface water temperature, year 2023, and CA EEZ
sst = (
    ds["water_temp"]
    .isel(depth=0)  #surface layer (depth = 0 m)
    .isel(time=slice(None,None,8)) #1/8th the time samples; only one reading per day
    .isel(
        lat=slice(None, None, 2), #every other latitude
        lon=slice(None, None, 2)) #every other longitude
     .sel(
                lat=slice(S, N), 
                lon=slice(W, E))
    .sel(time=slice("2023-01-01", "2023-12-31"))   #set to be for full year 2023
)

#%%
 #check that the spacing is exactly one day
sst.time.values[:4]
dt = np.diff(sst.time.values)
print(np.unique(dt))

#%%
#download just the subset
sst = sst.load()   

#sample max and min (idk if this is the right time to do this)
daily = xr.Dataset({
    "tmax": sst.resample(time="1D").max(),
    "tmin": sst.resample(time="1D").min(),
}).load()    
print(daily)

#%%
#writes the sst DataArray to a NetCDF file on disk
sst.to_netcdf("hycom_ca_eez_sst.nc")
daily

