### These scripts are used to prepare NC file for SINDBAD.

import pandas as pd

def cal_MultiYear_average(dat):

    """
    Inputs:
    # multiyear time series

    Outputs:
    # multiyear average time series
    
    """
    dat.index = pd.to_datetime(dat.index)
    day_of_year = dat.index.strftime('%m-%d')
    dat_ave = dat.groupby(day_of_year).mean()

    return dat_ave

def preprocess_nc(dat_nc, var):

    """
    Inputs:
    # dat_nc, nc dataset
    # var, variable

    Outputs:
    # dat, time series
    
    """

    dat = dat_nc[var].to_dataframe()[[var]].reset_index()
    dat.index = pd.DatetimeIndex(pd.to_datetime(dat['time']))
    dat = dat.drop(columns={'latitude', 'longitude', 'time'}, errors='ignore')

    return dat

def extend_to_fullseries(dat, start, end, temporal_scale='15D'):
    all_years_data = []
    for year in range(start, end + 1):
        year_dates = pd.date_range(f'{year}-01-01', f'{year}-12-31', freq='D')
        
        if len(year_dates) == 365:
            non_leap_index = [f"{d.month:02d}-{d.day:02d}" for d in year_dates]
            
            year_values = dat[non_leap_index].values
            year_series = pd.Series(year_values, index=year_dates)
        else:
            year_series = pd.Series(dat.values, index=year_dates)
        
        all_years_data.append(year_series)
    
    full_series = pd.concat(all_years_data)
    resampled_15d = full_series.resample(temporal_scale).mean()
    dat_full = pd.Series(index=full_series.index, dtype=float)
    
    for period_start, mean_value in resampled_15d.items():
        period_end = period_start + pd.Timedelta(days=14)
        period_dates = full_series.loc[period_start:period_end].index
        dat_full.loc[period_dates] = mean_value
        
    return dat_full