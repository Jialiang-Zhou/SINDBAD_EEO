import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from scipy.stats import pearsonr

def calculate_iav_and_correlation(observed_data, simulated_data, variable_name):

    observed_iav = calculate_iav_smoothed(observed_data, variable_name)
    simulated_iav = calculate_iav_smoothed(simulated_data, variable_name)

    observed_iav, simulated_iav = observed_iav.align(simulated_iav, join='inner')
    correlation, p_value = pearsonr(observed_iav.dropna(), simulated_iav.dropna())

    return correlation, p_value, observed_iav, simulated_iav


def calculate_iav_smoothed(data, variable_name, start_month=6, end_month=8):

    iav_results = pd.Series(index=data.index.year.unique(), dtype=float)

    for month in range(start_month, end_month + 1):

        monthly_data = data[data.index.month == month]
        monthly_data = monthly_data.groupby(monthly_data.index.year).mean()

        X = np.arange(len(monthly_data)).reshape(-1, 1)
        y = monthly_data[variable_name].values

        mask = ~np.isnan(y)
        X, y = X[mask], y[mask]

        if len(y) > 1:
            model = LinearRegression().fit(X, y)
            fitted_values = model.predict(X)
            iav = y - fitted_values
            iav_results.loc[monthly_data.index[mask]] = iav

    return iav_results