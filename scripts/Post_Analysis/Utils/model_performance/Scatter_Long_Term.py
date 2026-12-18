import os
import numpy as np
import matplotlib.pyplot as plt

from sklearn.metrics import mean_squared_error
from scipy.stats import gaussian_kde
from scipy.stats import pearsonr

from src.model_performance.cal_NashEfficiency import nash_sutcliffe_efficiency

def scatter(obs, sim, TITLE, order, var, xl, yl, SITENAME, Obj, long_term):
    fig, ax = plt.subplots(nrows=1, ncols=3, figsize=(15, 5), squeeze=False, sharex=False, sharey=False)
    plt.subplots_adjust(wspace=0.3)
    
    ax[0, 1].set_title(TITLE, fontsize=14, fontweight='bold')
    
    ' set order '
    ax[0, 0].text(-0.2, 1.05, order, 
             transform=ax[0, 0].transAxes, verticalalignment='top', 
             fontweight='bold', fontsize=14)
    """ Order """
    
    RMSE   = []
    NSE    = []
    CORR   = []
    VAR    = []
    PERIOD = []
    SITE   = []
    OBJ    = []
    
    for i_var in range(len(var)):
        varname = var[i_var]
        xlabel  = xl[i_var]
        ylabel  = yl[i_var]
        
        ' draw fig and calculation '
        rmse = mean_squared_error(obs[varname], sim[varname])
        nse = nash_sutcliffe_efficiency(obs[varname], sim[varname])
        corr, p_value = pearsonr(obs[varname], sim[varname])
        
        RMSE.append(rmse)
        NSE.append(nse)
        CORR.append(corr)
        PERIOD.append(long_term)
        SITE.append(SITENAME)
        OBJ.append(Obj)
        
        if i_var == 0:
            VAR.append('GPP')
        elif i_var == 1:
            VAR.append('Resp')
        elif i_var == 2:
            VAR.append('ET')
        
        ' Calculate point number '
        xy = np.vstack([obs[varname], sim[varname]])
        z = gaussian_kde(xy)(xy) * len(obs[varname])
        
        ' Sort the points by density '
        idx = z.argsort()
        x, y, z = obs[varname][idx], sim[varname][idx], z[idx]
        sc = ax[0, i_var].scatter(x, y, c=z, s=50, cmap='plasma', edgecolor='none')
        
        ' set range '
        y_min = int(min(obs[varname].min(), sim[varname].min()))
        y_max = int(max(obs[varname].max(), sim[varname].max()))
        y_ticks = np.linspace(np.ceil(y_min), np.floor(y_max), 5)
        y_min_bf = y_min - (y_max - y_min) * 0.1
        y_max_bf = y_max + (y_max - y_min) * 0.1
        
        ax[0, i_var].set_ylim(y_min_bf, y_max_bf)
        ax[0, i_var].set_yticks(y_ticks)
        ax[0, i_var].set_yticklabels([f'{int(tick)}' for tick in y_ticks], fontsize=10)
        
        ax[0, i_var].set_xlim(y_min_bf, y_max_bf)
        ax[0, i_var].set_xticks(y_ticks)
        ax[0, i_var].set_xticklabels([f'{int(tick)}' for tick in y_ticks], fontsize=10)
        
        ' 1:1 and fitted line '
        ax[0, i_var].plot([y_min_bf, y_max_bf], [y_min_bf, y_max_bf], 'k--', label='1:1 Line', lw=2)
        
        ' label order & results '
        ax[0, i_var].text(0.05, 0.95, f'RMSE = {rmse:.2f}', 
                              transform=ax[0, i_var].transAxes, verticalalignment='top', fontsize=10)
        ax[0, i_var].text(0.05, 0.90, f'NSE = {nse:.2f}', 
                              transform=ax[0, i_var].transAxes, verticalalignment='top', fontsize=10)
        if p_value < 0.001:
            stars = '***'
        elif p_value < 0.01:
            stars = '**'
        elif p_value < 0.05:
            stars = '*'
        else:
            stars = ''
        ax[0, i_var].text(0.05, 0.85, f'corr = {corr:.2f} {stars}', 
                              transform=ax[0, i_var].transAxes, verticalalignment='top', fontsize=10)
        
        ' set ax label and legend '
        ax[0, i_var].set_xlabel(xlabel, fontsize=10)
        ax[0, i_var].set_ylabel(ylabel, fontsize=10)
        ax[0, i_var].legend()
        
        ' set color map '
        cb = fig.colorbar(sc, ax=ax[0, i_var])
        cb.set_label('Data number', fontsize=10)
    
    output_dir = f"/Net/Groups/BGI/scratch/jzhou/VOM/EU/Long_Term/Results/Model_Performance/Long_Term/{SITENAME}/{long_term}"
    os.makedirs(output_dir, exist_ok=True)
    filename = f"MP_{Obj}.png"
    plt.savefig(os.path.join(output_dir, filename), format='png', bbox_inches='tight', dpi=300)

    plt.close()

    return RMSE, NSE, CORR, VAR, PERIOD, SITE, OBJ
    