""" Model Performance -- Scatter """


import os
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns


def scatter_boxplot(D, order, selection, colors):
    
    fig, axes = plt.subplots(1, 3, figsize=(9, 3.5), sharex=True, sharey=False)
    plt.subplots_adjust(hspace=0.1, wspace=0.1) 
    axes = axes.flatten()
    
    for i_or, ax in enumerate(axes):
        d1 = D[D['type'] == selection[i_or]][['rmse', 'nse', 'corr']]
    
        ' RMSE '
        sns.stripplot(data=d1['rmse'], jitter=0.3, ax=ax, color=colors[0], size=8, alpha=0.8)
        
        q25, median, q75 = np.percentile(d1['rmse'], [25, 50, 75])
        ax.plot([0, 0], [q25, q75], color='black', linewidth=2)
        ax.scatter(0, median, color='black', s=50, zorder=3)
        ax.text(0.1, median, f'{median:.2f}', verticalalignment='center', fontsize=10)
        
        ' set order '
        ax.text(-0.18, 1.00, order[i_or], 
                transform=ax.transAxes, verticalalignment='top', 
                fontsize=14, fontweight='bold')
    
        ' set range '
        y_min = round(min(d1['rmse']))
        y_max = round(max(d1['rmse']))
        y_ticks = np.linspace(np.ceil(y_min), np.floor(y_max), 4)
        y_min_bf = y_min - (y_max - y_min) * 0.1
        y_max_bf = y_max + (y_max - y_min) * 0.1
    
        ax.set_xlim([-0.5, 3])
        ax.set_xticks([0, 1, 2])
        ax.set_xticklabels(['RMSE', 'NSE', 'CORR'], fontsize=10)
        ax.set_ylim(y_min_bf, y_max_bf)
        ax.set_yticks(y_ticks)
        ax.set_yticklabels([f'{int(tick)}' for tick in y_ticks], fontsize=10)
    
        ' set ax label '
        ax.set_ylabel('RMSE value')

        ''' double y axis '''
        ax2 = ax.twinx()
        
        sns.stripplot(data=[d1['nse']], jitter=0.3, ax=ax2, color=colors[1], size=8, alpha=0.8)
        sns.stripplot(data=[d1['corr']], jitter=0.3, ax=ax2, color=colors[2], size=8, alpha=0.8)
        
        for i, group_data in enumerate([d1['nse'], d1['corr']], start=1):
            q25, median, q75 = np.percentile(group_data, [25, 50, 75])
            ax2.plot([i, i], [q25, q75], color='black', linewidth=2)
            ax2.scatter(i, median, color='black', s=50, zorder=3)
            ax2.text(i + 0.1, median, f'{median:.2f}', verticalalignment='center', fontsize=10)
    
        ' set range '
        y_min = round(min( d1['nse'].min(), d1['corr'].min() ))
        y_max = round(max( d1['nse'].max(), d1['corr'].max()))
        y_ticks = np.linspace(np.ceil(y_min), np.floor(y_max), 4)
        y_min_bf = y_min - (y_max - y_min) * 0.1
        y_max_bf = y_max + (y_max - y_min) * 0.1
    
        ax2.set_ylim(y_min_bf, y_max_bf)
        ax2.set_yticks(y_ticks)
        ax2.set_yticklabels([f'{tick:.1f}' for tick in y_ticks], fontsize=10)
    
        ' set ax label '
        ax2.set_ylabel('NSE / CORR value')
    
    plt.tight_layout()
    
    output_dir = "/Net/Groups/BGI/scratch/jzhou/VOM/EU/Figure/Scatter_Boxplot"
    os.makedirs(output_dir, exist_ok=True)
    plt.savefig(os.path.join(output_dir, "scatter_boxplot.png"), format='png', bbox_inches='tight', dpi=300)

    plt.close()


def scatter_histogram(D, order, selection, colors):
    
    fig, axes = plt.subplots(1, 3, figsize=(9, 3.5), sharex=True, sharey=False)
    plt.subplots_adjust(hspace=0.1, wspace=0.1) 
    axes = axes.flatten()
    
    for i_or, ax in enumerate(axes):
        d1 = D[D['type'] == selection[i_or]][['rmse', 'nse', 'corr']]
    
        ' RMSE '
        sns.stripplot(data=d1['rmse'], jitter=0.3, ax=ax, color=colors[0], size=8, alpha=0.8)
        
        q25, median, q75 = np.percentile(d1['rmse'], [25, 50, 75])
        ax.plot([0, 0], [q25, q75], color='black', linewidth=2)
        ax.scatter(0, median, color='black', s=50, zorder=3)
        ax.text(0.1, median, f'{median:.2f}', verticalalignment='center', fontsize=10)
        
        ' set order '
        ax.text(-0.18, 1.00, order[i_or], 
                transform=ax.transAxes, verticalalignment='top', 
                fontsize=14, fontweight='bold')
    
        ' set range '
        y_min = round(min(d1['rmse']))
        y_max = round(max(d1['rmse']))
        y_ticks = np.linspace(np.ceil(y_min), np.floor(y_max), 4)
        y_min_bf = y_min - (y_max - y_min) * 0.1
        y_max_bf = y_max + (y_max - y_min) * 0.1
    
        ax.set_xlim([-0.5, 3])
        ax.set_xticks([0, 1, 2])
        ax.set_xticklabels(['RMSE', 'NSE', 'CORR'], fontsize=10)
        ax.set_ylim(y_min_bf, y_max_bf)
        ax.set_yticks(y_ticks)
        ax.set_yticklabels([f'{int(tick)}' for tick in y_ticks], fontsize=10)
    
        ' set ax label '
        ax.set_ylabel('RMSE value')

        ''' double y axis '''
        ax2 = ax.twinx()
        
        sns.stripplot(data=[d1['nse']], jitter=0.3, ax=ax2, color=colors[1], size=8, alpha=0.8)
        sns.stripplot(data=[d1['corr']], jitter=0.3, ax=ax2, color=colors[2], size=8, alpha=0.8)
        
        for i, group_data in enumerate([d1['nse'], d1['corr']], start=1):
            q25, median, q75 = np.percentile(group_data, [25, 50, 75])
            ax2.plot([i, i], [q25, q75], color='black', linewidth=2)
            ax2.scatter(i, median, color='black', s=50, zorder=3)
            ax2.text(i + 0.1, median, f'{median:.2f}', verticalalignment='center', fontsize=10)
    
        ' set range '
        y_min = round(min( d1['nse'].min(), d1['corr'].min() ))
        y_max = round(max( d1['nse'].max(), d1['corr'].max()))
        y_ticks = np.linspace(np.ceil(y_min), np.floor(y_max), 4)
        y_min_bf = y_min - (y_max - y_min) * 0.1
        y_max_bf = y_max + (y_max - y_min) * 0.1
    
        ax2.set_ylim(y_min_bf, y_max_bf)
        ax2.set_yticks(y_ticks)
        ax2.set_yticklabels([f'{tick:.1f}' for tick in y_ticks], fontsize=10)
    
        ' set ax label '
        ax2.set_ylabel('NSE / CORR value')
    
    plt.tight_layout()
    
    output_dir = "/Net/Groups/BGI/scratch/jzhou/VOM/EU/Figure/Scatter_Boxplot"
    os.makedirs(output_dir, exist_ok=True)
    plt.savefig(os.path.join(output_dir, "scatter_boxplot.png"), format='png', bbox_inches='tight', dpi=300)

    plt.close()