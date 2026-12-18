
### These scripts are used to read SINDBAD relevant data for analysis
import pandas as pd
import os
import matplotlib.pyplot as plt

def getObservation(obs, variable, start, end, select_month, temporal_scale, mean_type='mean'):

    OBS = obs[variable].to_dataframe()[variable].reset_index()
    OBS.index = pd.DatetimeIndex(pd.to_datetime(OBS['time']))
    OBS = OBS.loc[start : end]
    OBS = OBS[OBS.index.month.isin(select_month)]
    OBS = OBS.drop(columns={'latitude', 'longitude', 'time'}, errors='ignore')

    if mean_type == 'mean':
        OBS = OBS.resample(temporal_scale).mean()
    elif mean_type == 'sum':
        OBS = OBS.resample(temporal_scale).sum()

    if variable == 'LE':
        OBS = OBS * 0.4081632653 # from MJ m-2 d-1 to mm/day

    return OBS

def get_Obs_soil(obs, variable):
    """ Get the soil observation data from the observation dataset.

    variable: 'CLYPPT_SoilGrids', 'SNDPPT_SoilGrids', 'SLTPPT_SoilGrids'
    """
    OBS = obs[variable].to_dataframe()[variable].reset_index()
    OBS.index = pd.DatetimeIndex(pd.to_datetime(OBS['depth_soilGrids']))
    OBS = OBS.drop(columns={'latitude', 'longitude', 'depth_soilGrids'}, errors='ignore')
    OBS = OBS.mean()

    return OBS

def getSimulation(sim, variable, start, end, select_month):

    simulation = sim[variable].to_dataframe()
    simulation = simulation.reset_index()
    simulation = simulation.groupby('time')[variable].sum()
    simulation = simulation.reset_index()

    simulation.index = pd.DatetimeIndex(pd.to_datetime(simulation['time']))
    simulation = simulation.loc[start:end]
    simulation = simulation[simulation.index.month.isin(select_month)]

    simulation = simulation.drop(columns={'latitude', 'longitude', 'time'}, errors='ignore')
    
    return simulation

def get_Stressor(sim, variable, start, end, select_month, order):
    """
    Get the stressor data from the simulation dataset.

    Order is the climatic stressor index
    """

    stressor = sim[variable].to_dataframe()[variable].reset_index()
    stressor.index = pd.DatetimeIndex(pd.to_datetime(stressor['time']))
    stressor = stressor[stressor['gpp_climate_stressors_idx'] == order + 1]
    stressor = stressor.loc[start:end]
    stressor = stressor[stressor.index.month.isin(select_month)]
    stressor = stressor.drop(columns={'latitude', 'longitude', 'time', 'gpp_climate_stressors_idx'}, errors='ignore')
    
    return stressor

def get_cEco(sim, variable, start, end, select_month, order):
    """
    Get the cEco data from the simulation dataset.

    Order is the climatic cEco index
    """

    cEco = sim[variable].to_dataframe()[variable].reset_index()
    cEco.index = pd.DatetimeIndex(pd.to_datetime(cEco['time']))
    cEco = cEco[cEco['d_cEco'] == order + 1]
    cEco = cEco.loc[start:end]
    cEco = cEco[cEco.index.month.isin(select_month)]
    cEco = cEco.drop(columns={'latitude', 'longitude', 'time', 'd_cEco'}, errors='ignore')
    
    return cEco

def get_soilW(sim, variable, start, end, select_month, order):
    """
    Get the soil water data from the simulation dataset.

    Order is the soil layer index, where order=0 is the top layer, order=1 is the second layer, and so on.
    """

    soilW = sim[variable].to_dataframe()[variable].reset_index()
    soilW.index = pd.DatetimeIndex(pd.to_datetime(soilW['time']))
    soilW = soilW[soilW['d_soil'] == order + 1]
    soilW = soilW.loc[start:end]
    soilW = soilW[soilW.index.month.isin(select_month)]
    soilW = soilW.drop(columns={'latitude', 'longitude', 'time', 'd_soil'}, errors='ignore')
    
    return soilW   

def saveFigure(base_dir, site_name, figure_name, variable, format):

    # output_dir = f"{base_dir}/{site_name}/{vartype}/"
    output_dir = f"{base_dir}/{site_name}/"
    os.makedirs(output_dir, exist_ok=True)
    
    # Format variable as 3-digit number (001, 002, etc.)
    variable_formatted = f"{variable + 1:03d}"
    fig_folder = os.path.join(output_dir, f"{variable_formatted}_{figure_name[variable]}.{format}")
    
    if format == 'png':
        plt.savefig(fig_folder, format=format, bbox_inches='tight', dpi=600, pad_inches=0.1)
    elif format == 'svg':
        plt.savefig(fig_folder, format=format, bbox_inches='tight', pad_inches=0.05)

    plt.close()