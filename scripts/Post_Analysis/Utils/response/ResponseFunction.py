""" Response -- LOWESS """

import os
import numpy as np
import matplotlib.pyplot as plt
from statsmodels.nonparametric.smoothers_lowess import lowess


def response_function(weather, ds, df, eu_site, filename, var, cf, x_label, y_label, order1, order2, colors):

    fig, ax = plt.subplots(nrows=len(cf), ncols=2, figsize=(9, 7), squeeze=False, sharex=False, sharey=False)
    plt.subplots_adjust(hspace=0.15, wspace=0.15) 

    ' et & gpp '
    for i_cf in range(len(cf)):
        x1 = weather['vpd']
        x2 = df['su']
    
        y = df[var[i_cf]]

        ' loess parameters '
        ratio = 0.4

        ''' vpd '''
        loess_result = lowess(y, x1, frac=ratio)
        x_smooth = loess_result[:, 0]
        y_smooth = loess_result[:, 1]

        ' draw '
        ax[i_cf, 0].scatter(x1, y, alpha=0.4, c=colors)
        ax[i_cf, 0].plot(x_smooth, y_smooth, color='k', label=x_label[i_cf], lw=4, ls='--')

        ' set range '
        y_min = int(min(y.min(), y.min()))
        y_max = int(max(y.max(), y.max()))
        y_ticks = np.linspace(np.ceil(y_min), np.floor(y_max), 5)
        y_min_bf = y_min - (y_max - y_min) * 0.2
        y_max_bf = y_max + (y_max - y_min) * 0.2

        x_min = int(x1.min())
        x_max = int(x1.max())
        x_ticks = np.linspace(np.ceil(x_min), np.floor(x_max), 6)
        x_min_bf = x_min - (x_max - x_min) * 0.05
        x_max_bf = x_max + (x_max - x_min) * 0.05
        
        ax[i_cf, 0].set_ylim(y_min_bf, y_max_bf)
        ax[i_cf, 0].set_yticks(y_ticks)
        ax[i_cf, 0].set_yticklabels([f'{int(tick)}' for tick in y_ticks], fontsize=10)

        ax[i_cf, 0].set_xlim(x_min_bf, x_max_bf)
        ax[i_cf, 0].set_xticks(x_ticks)
        ax[i_cf, 0].set_xticklabels([f'{int(tick)}' for tick in x_ticks], fontsize=10)

        ' label orders '
        ax[i_cf, 0].text(-0.1, 1.00, order1[i_cf], 
                 transform=ax[i_cf, 0].transAxes, verticalalignment='top', 
                 fontsize=14, fontweight='bold')

        ' set ax label and legend '
        
        ax[i_cf, 0].set_ylabel(y_label[i_cf], fontsize=10)
        # if i_cf == 0:
        #     ax[i_cf, 0].legend(loc='upper left')

        ''' su '''
        loess_result = lowess(y, x2, frac=ratio)
        x_smooth = loess_result[:, 0]
        y_smooth = loess_result[:, 1]

        ' draw '
        ax[i_cf, 1].scatter(x2, y, alpha=0.3, c=colors)
        ax[i_cf, 1].plot(x_smooth, y_smooth, color='k', label=x_label[i_cf], lw=4, ls='--')

        ' set range '
        x_min = x2.min()
        x_max = x2.max()
        x_ticks = np.linspace(x_min, x_max, 6)
        x_min_bf = x_min - (x_max - x_min) * 0.1
        x_max_bf = x_max + (x_max - x_min) * 0.1
        
        ax[i_cf, 1].set_xlim(x_min_bf, x_max_bf)
        ax[i_cf, 1].set_xticks(x_ticks)
        ax[i_cf, 1].set_xticklabels([f'{tick:.2f}' for tick in x_ticks], fontsize=10)

        ax[i_cf, 1].set_ylim(y_min_bf, y_max_bf)
        ax[i_cf, 1].set_yticks(y_ticks)
        ax[i_cf, 1].set_yticklabels([f'{int(tick)}' for tick in y_ticks], fontsize=10)

        ax[i_cf, 1].text(-0.1, 1.00, order2[i_cf], 
                 transform=ax[i_cf, 1].transAxes, verticalalignment='top', 
                 fontsize=14, fontweight='bold')

        if i_cf == 1:
            ax[i_cf, 0].set_xlabel(x_label[0], fontsize=10)
            ax[i_cf, 1].set_xlabel(x_label[1], fontsize=10)
        # if i_cf == 0:
        #     ax[i_cf, 1].legend(loc='upper left')

    output_dir = os.path.join("/Net/Groups/BGI/scratch/jzhou/VOM/EU/Figure", eu_site[filename].item())
    os.makedirs(output_dir, exist_ok=True)
    plt.savefig(os.path.join(output_dir, "response_function.png"), format='png', bbox_inches='tight', dpi=300)

    plt.close()
    