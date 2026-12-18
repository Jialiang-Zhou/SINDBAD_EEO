### These scripts are used to calculate X (Chi) from different ways

import xarray as xr
import pandas as pd
import numpy as np
from pyrealm.pmodel import PModel, PModelEnvironment

# ======== P Model =========
def calculate_Chi_from_PModel(nc_path, var):
    """
    Calculate optimal Chi (Chi_opt) from the P-model.
    
    --- Inputs:
    site_list: list of site information, including name, latitude, longitude
    site_index: int
    nc file: str, path to the netCDF file containing necessary variables
    var: variable list, including 'TA_ERAIv2_gfld', 'PA_ERAIv2_gfld', 'VPD_ERAIv2_gfld', 'atmCO2_NOAA_MLO', 'SW_IN_ERAIv2_gfld'.
    ta: pd.Series of air temperature, daily temporal resolution, deg C
    pres: pd.Series of air pressure, daily temporal resolution, Pa
    vpd: pd.Series of vapor pressure deficit, daily temporal resolution, Pa
    co2: pd.Series of atmospheric CO2 concentration, daily temporal resolution, ppm

    --- Outputs:
    Chi_opt: pd.Series of optimal Chi, weekly temporal resolution
    """
    numeric_cols = ['ta', 'pres', 'vpd', 'ca']

    ds = xr.open_dataset(nc_path)

    i = 0
    ta = ds[var[i]].to_dataframe()[[var[i]]].reset_index()
    ta.index = pd.DatetimeIndex(pd.to_datetime(ta['time']))
    ta = ta.drop(columns={'latitude', 'longitude', 'time'}, errors='ignore')

    i = 1
    pres = ds[var[i]].to_dataframe()[[var[i]]].reset_index()
    pres.index = pd.DatetimeIndex(pd.to_datetime(pres['time']))
    pres = pres.drop(columns={'latitude', 'longitude', 'time'}, errors='ignore')

    i = 2
    vpd = ds[var[i]].to_dataframe()[[var[i]]].reset_index()
    vpd.index = pd.DatetimeIndex(pd.to_datetime(vpd['time']))
    vpd = vpd.drop(columns={'latitude', 'longitude', 'time'}, errors='ignore')

    i = 3
    ca = ds[var[i]].to_dataframe()[[var[i]]].reset_index()
    ca.index = pd.DatetimeIndex(pd.to_datetime(ca['time']))
    ca = ca.drop(columns={'latitude', 'longitude', 'time'}, errors='ignore')

    full_date_range = ca.index
    forcing = pd.DataFrame(index=full_date_range)

    forcing['ta'] = ta
    forcing['pres'] = pres / 1000 # original units is wrong, need divide by 1000 to convert to Pa
    forcing['vpd'] = vpd
    forcing['ca'] = ca

    weekly_df = forcing[numeric_cols].resample('W-MON').mean()

    results = pd.DataFrame(index=full_date_range)

    for col in ['chi']:
        results[col] = np.nan

    for week_start in weekly_df.index:
            
        week_end = week_start + pd.Timedelta(days=6)
        week_data = weekly_df.loc[week_start]
        
        env = PModelEnvironment(
            tc=week_data["ta"], 
            patm=week_data["pres"],  # hPa to Pa
            vpd=week_data["vpd"],    # kPa to Pa
            co2=week_data["ca"]
        )
        
        model = PModel(env, method_optchi="prentice14")
        chi = model.optchi.chi

        results.loc[week_start:week_end, 'temp'] = week_data["ta"]
        results.loc[week_start:week_end, 'pres'] = week_data["pres"]
        results.loc[week_start:week_end, 'vpd'] = week_data["vpd"]
        results.loc[week_start:week_end, 'ca'] = week_data["ca"]
        results.loc[week_start:week_end, 'chi'] = float(chi)

    Chi_opt = results['chi']

    return Chi_opt