import numpy as np

def nash_sutcliffe_efficiency(observed, simulated):
    """
    Calculate Nash-Sutcliffe Efficiency (NSE)
    
    input:
    observed -- obseervation, ground true, ...
    simulated -- simulation results
    
    output:
    NSE value
    """
    
    observed_mean = np.mean(observed)
    numerator = np.sum((observed - simulated) ** 2)
    denominator = np.sum((observed - observed_mean) ** 2)
    nse = 1 - (numerator / denominator)
    
    return nse
    