### These scripts are used to extra remote sensing data
import pandas as pd
import xarray as xr
import numpy as np
from scipy.signal import savgol_filter
from scipy.interpolate import CubicSpline

def AGB_ESACCI(years, lat, lon, full_time_index):
    """
    This function is used to extract AGB from ESACCI AGB dataset.
    """

    AGB = pd.DataFrame(index=full_time_index, columns=['AGB_gC_m2'])

    for year in years:
        
        agb_folder = f'/Net/Groups/BGI/data/DataStructureMDI/DATA/Incoming/ESACCI/AGB/v4.0/netcdf/ESACCI-BIOMASS-L4-AGB-MERGED-100m-{year}-fv4.0.nc'
        dat = xr.open_dataset(agb_folder)

        lat_idx = (np.abs(dat['lat'] - lat)).argmin().item()
        lon_idx = (np.abs(dat['lon'] - lon)).argmin().item()
        
        # 5 * 5 >> 500m resolution
        lat_slice = slice(max(0, lat_idx - 2), min(len(dat['lat']), lat_idx + 3))
        lon_slice = slice(max(0, lon_idx - 2), min(len(dat['lon']), lon_idx + 3))

        agb = dat['agb'].isel(lat=lat_slice, lon=lon_slice)
        mean_agb = agb.mean().item()

        # from Mg/ha to g/m2
        mean_agb *= 100

        # from g/m2 to gC/m2, assuming 50% carbon content
        # refer to [1. Fang, J., Oikawa, T., Kato, T., Mo, W. & Wang, Z. Biomass carbon accumulation by Japan’s forests from 1947 to 1995. Global Biogeochemical Cycles 19, (2005).]
        mean_agb *= 0.5

        if mean_agb == 0:
            mean_agb = np.nan

        AGB.loc[f'{year}-01-01', 'AGB_gC_m2'] = mean_agb

    return AGB

def safe_open(path):
    da = xr.open_dataarray(path)
    
    # Remove 'number' dim if present
    if 'number' in da.dims:
        da = da.isel(number=0)
    
    # Remove 'number' coordinate if still present
    if 'number' in da.coords:
        da = da.drop_vars('number')

    da['time'] = da['time'].dt.floor('D')  

    return da

def daily_GIMMS(year_start, year_end):
    """
    This function is used to combine multi year's GIMMS nc files.

    Input:
    year_start: the year when GIMMS data starts
    year_end: the year when GIMMS data ends

    Output:
    full_year_ds: [time, lat, lon]
    """

    all_years_ds_list = []

    for year in range(year_start, year_end + 1):
        forcing_list = []
        for month in range(1, 13):
            # daily foring
            lai_da = safe_open(f'/Net/Groups/BGI/work_3/ML4HES/data/LAI_gimms4g/LAI_daily_{year}_{month:02d}.nc')
            lai_da = lai_da.rename({"latitude": "lat", "longitude": "lon"})
            lai_da = lai_da.interpolate_na(dim='lat', method='linear', limit=10)
            lai_da = lai_da.interpolate_na(dim='lon', method='linear', limit=10)
            lai_da = lai_da.fillna(0.0)

            forcing_ds = xr.merge([lai_da])
            forcing_list.append(forcing_ds)

        full_year_ds = xr.concat(forcing_list, dim='time')
        all_years_ds_list.append(full_year_ds)

    full_ds = xr.concat(all_years_ds_list, dim='time')

    return full_ds



def daily_LAI(site_list, site_index, file_list, window_length=7, polyorder=2):
    """
    This function uses CubicSpline to interpolate the 8-day LAI data to daily resolution, and then use SG-filter to refine the data.

    Input:
    site_list: list of site information, including name, latitude, longitude
    site_index: int
    file_list: list of file paths containing 8-day LAI data
    window_length: int, length of the SG filter window (default is 7)
    polyorder: int, order of the polynomial used in the SG filter (default is 2)

    Output:
    lai_daily_sg: pd.Series of daily LAI, with nan/inf.
    """

    ### based on site's lat and lon to find the nearest pixel
    site_name = site_list['site'][site_index]
    lat = site_list['lat'][site_index]
    lon = site_list['lon'][site_index]
    glass_lai = xr.open_dataset(file_list[0])
    lat_idx = (np.abs(glass_lai['latitude'] - lat)).argmin() # but why minus?
    lon_idx = (np.abs(glass_lai['longitude'] - lon)).argmin()

    ### raw data
    lai_8day_list = []
    for file in file_list:
        lai = xr.open_dataset(file)
        lai_8day = lai['LAI'][:, lat_idx, lon_idx].to_pandas()
        lai_8day_list.append(lai_8day)

    lai_8day_o = pd.concat(lai_8day_list).reset_index()
    lai_8day_o.columns = ['time', 'LAI']

    ### process the nan or inf
    nan_inf_mask = lai_8day_o['LAI'].isna() | np.isinf(lai_8day_o['LAI'])

    lai_8day_df = copy.deepcopy(lai_8day_o)
    lai_8day_df['LAI'] = lai_8day_df['LAI'].fillna(method='ffill').fillna(method='bfill')
    lai_8day_df['LAI'] = lai_8day_df['LAI'].replace([np.inf, -np.inf], np.nan)
    lai_8day_df['LAI'] = lai_8day_df['LAI'].fillna(method='ffill').fillna(method='bfill')
    lai_8day_df['LAI'] = lai_8day_df['LAI'].fillna(0)

    ### time information -- for 8day series
    data_info = lai_8day_df['time']

    ### time information -- for daily series
    start_year = data_info.iloc[0].year
    end_year = data_info.iloc[-1].year
    start_date = f"{start_year}-01-01"
    end_date = f"{end_year}-12-31"
    time_daily = pd.date_range(start_date, end_date, freq='D')

    ### CubicSpline -- from 8-day to daily
    cs = CubicSpline(data_info.astype(int), lai_8day_df['LAI'])
    lai_daily_spline = cs(time_daily.astype(int))
    lai_daily_spline = pd.Series(lai_daily_spline, index=time_daily)

    lai_daily_spline = lai_daily_spline.clip(lower=0)

    ### SG filtering -- refine daily series
    ### Based on the pre-exp, the window length should be 7. -- polyorders=2 (avoid over-fitting). And 7 also responds to the 8-day series.
    lai_daily_sg = savgol_filter(lai_daily_spline, window_length=window_length, polyorder=polyorder)
    lai_daily_sg = pd.Series(lai_daily_sg, index=time_daily)

    lai_daily_sg = lai_daily_sg.clip(lower=0)

    # Replace daily series with original nan/inf
    nan_inf_times = lai_8day_df['time'][nan_inf_mask]
    for t in nan_inf_times:
        week_start = pd.to_datetime(t)
        week_end = week_start + pd.Timedelta(days=6)
        mask = (lai_daily_sg.index >= week_start) & (lai_daily_sg.index <= week_end)
        lai_daily_sg[mask] = np.nan

    return lai_daily_sg, lai_8day_o, lai_8day_df