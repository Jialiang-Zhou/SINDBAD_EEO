### These scripts are used to compare data distribution between Fluxnet and ERA5 data.

import numpy as np

from scipy.stats import wasserstein_distance
from scipy.spatial.distance import jensenshannon

def data_distribution_compare_wasser(fluxnet_data, era5_data, variable, bins):
    fluxnet_values = fluxnet_data[variable].values.flatten()
    era5_values = era5_data[variable].values.flatten()
    
    # Calculate Wasserstein Distance
    wasserstein_dist = wasserstein_distance(fluxnet_values, era5_values)
    
    return wasserstein_dist

def data_distribution_compare_jens(fluxnet_data, era5_data, variable, bins):
    fluxnet_values = fluxnet_data[variable].values.flatten()
    era5_values = era5_data[variable].values.flatten()
    
    fluxnet_hist, _ = np.histogram(fluxnet_values, bins=bins, density=True)
    era5_hist, _ = np.histogram(era5_values, bins=bins, density=True)
    
    # Normalize histograms to ensure they sum to 1
    fluxnet_hist = fluxnet_hist / np.sum(fluxnet_hist)
    era5_hist = era5_hist / np.sum(era5_hist)
    
    # Calculate Jensen-Shannon Divergence
    js_divergence = jensenshannon(fluxnet_hist, era5_hist)
    
    return js_divergence

def data_distribution_compare_kl(fluxnet_data, era5_data, variable, bins):
    fluxnet_values = fluxnet_data[variable].values.flatten()
    era5_values = era5_data[variable].values.flatten()
    
    fluxnet_hist, _ = np.histogram(fluxnet_values, bins=bins, density=True)
    era5_hist, _ = np.histogram(era5_values, bins=bins, density=True)
    
    # Calculate the Kullback-Leibler divergence as a measure of similarity
    kl_divergence = np.sum(np.where(fluxnet_hist != 0, fluxnet_hist * np.log(fluxnet_hist / (era5_hist + 1e-10)), 0))

    max_kl_divergence = np.log(len(fluxnet_hist))  # Maximum possible KL divergence
    normalized_kl = kl_divergence / max_kl_divergence
    
    return normalized_kl