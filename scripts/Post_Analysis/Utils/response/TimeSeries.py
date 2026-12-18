""" Draw time series """

import os
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

from scipy.signal import savgol_filter

def time_series(obs, d_ncp, d_npp, d_wued, d_wueh, d_root_bio, var, TYPE, colors, ylabel, long_term, SITENAME, criteria, order):
    
    plt.figure(figsize=(5, 5))
    
    ax = plt.gca()
    ax.text(-0.08, 1.00, order, transform=ax.transAxes, fontsize=14, fontweight='bold')

    savgol_filter(d_ncp[var], window_length=15, polyorder=2)

    # # Original
    # plt.plot(d_ncp.index, d_ncp[var], label=TYPE[0], c=colors[0], lw=1.5)
    # plt.plot(d_npp.index, d_npp[var], label=TYPE[1], c=colors[1], lw=1.5)
    # plt.plot(d_wued.index, d_wued[var], label=TYPE[2], c=colors[2], lw=1.5)
    # plt.plot(d_wueh.index, d_wueh[var], label=TYPE[3], c=colors[3], lw=1.5)
    # plt.plot(d_root_bio.index, d_root_bio[var], label=TYPE[4], c=colors[4], lw=1.5)
    # plt.plot(obs.index, obs[var], label='obs', c=colors[5], lw=1.5)

    # S-G 
    plt.plot(d_ncp.index, savgol_filter(d_ncp[var], window_length=15, polyorder=2), label=TYPE[0], c=colors[0], lw=1.5)
    plt.plot(d_npp.index, savgol_filter(d_npp[var], window_length=15, polyorder=2), label=TYPE[1], c=colors[1], lw=1.5)
    plt.plot(d_wued.index, savgol_filter(d_wued[var], window_length=15, polyorder=2), label=TYPE[2], c=colors[2], lw=1.5)
    plt.plot(d_wueh.index, savgol_filter(d_wueh[var], window_length=15, polyorder=2), label=TYPE[3], c=colors[3], lw=1.5)
    plt.plot(d_root_bio.index, savgol_filter(d_root_bio[var], window_length=15, polyorder=2), label=TYPE[4], c=colors[4], lw=1.5)
    plt.plot(obs.index, savgol_filter(obs[var], window_length=15, polyorder=2), label='obs', c=colors[5], lw=1.5)

    ax.text(0.1, 0.95, f'NCP: {np.mean(savgol_filter(d_ncp[var], window_length=15, polyorder=2)):.2f}', transform=ax.transAxes, fontsize=10, fontweight='bold')
    ax.text(0.1, 0.90, f'NPP: {np.mean(savgol_filter(d_npp[var], window_length=15, polyorder=2)):.2f}', transform=ax.transAxes, fontsize=10, fontweight='bold')
    ax.text(0.1, 0.85, f'WUEd: {np.mean(savgol_filter(d_wued[var], window_length=15, polyorder=2)):.2f}', transform=ax.transAxes, fontsize=10, fontweight='bold')
    ax.text(0.1, 0.80, f'WUEh: {np.mean(savgol_filter(d_wueh[var], window_length=15, polyorder=2)):.2f}', transform=ax.transAxes, fontsize=10, fontweight='bold')
    ax.text(0.1, 0.75, f'Root_bio: {np.mean(savgol_filter(d_root_bio[var], window_length=15, polyorder=2)):.2f}', transform=ax.transAxes, fontsize=10, fontweight='bold')
    ax.text(0.1, 0.70, f'Obs: {np.mean(savgol_filter(obs[var], window_length=15, polyorder=2)):.2f}', transform=ax.transAxes, fontsize=10, fontweight='bold')
    
    if criteria == True:
        plt.legend(loc='upper right')
    
    plt.ylabel(ylabel, fontsize=12, fontweight='bold')
    plt.title(f'Period: {long_term} year', fontsize=14, fontweight='bold')

    if var == 'gpp':
        y_min = 0
        y_max = 30
    elif var == 'et':
        y_min = 0
        y_max = 20
    else:
        # Ensure min and max are calculated correctly
        y_min = min(d_ncp[var].min(), d_npp[var].min(), d_wued[var].min(), d_wueh[var].min(), d_root_bio[var].min(), obs[var].min())
        y_max = max(d_ncp[var].max(), d_npp[var].max(), d_wued[var].max(), d_wueh[var].max(), d_root_bio[var].max(), obs[var].max())
        
    # # Convert to integers if needed
    # y_min = int(y_min) if isinstance(y_min, (int, float)) else y_min
    # y_max = int(y_max) if isinstance(y_max, (int, float)) else y_max

    y_ticks = np.linspace(np.ceil(y_min), np.floor(y_max), 5)
    y_min_bf = y_min - (y_max - y_min) * 0.1
    y_max_bf = y_max + (y_max - y_min) * 0.1
    
    plt.ylim(y_min_bf, y_max_bf)
    
    output_dir = f"/Net/Groups/BGI/scratch/jzhou/VOM/EU/Long_Term/Results/Time_Series/{SITENAME}/{var}"
    os.makedirs(output_dir, exist_ok=True)
    filename = f"TS_{long_term}.png"
    plt.savefig(os.path.join(output_dir, filename), format='png', bbox_inches='tight', dpi=300)

    plt.close()


def time_series_wue(d_ncp, d_npp, d_wued, d_wueh, d_root_bio, var, TYPE, colors, ylabel, long_term, SITENAME, criteria, order):
    
    plt.figure(figsize=(5, 5))
    
    ax = plt.gca()
    ax.text(-0.08, 1.00, order, transform=ax.transAxes, fontsize=14, fontweight='bold')

    # # Original
    # plt.plot(d_ncp.index, d_ncp[var], label=TYPE[0], c=colors[0], lw=1.5)
    # plt.plot(d_npp.index, d_npp[var], label=TYPE[1], c=colors[1], lw=1.5)
    # plt.plot(d_wued.index, d_wued[var], label=TYPE[2], c=colors[2], lw=1.5)
    # plt.plot(d_wueh.index, d_wueh[var], label=TYPE[3], c=colors[3], lw=1.5)
    # plt.plot(d_root_bio.index, d_root_bio[var], label=TYPE[4], c=colors[4], lw=1.5)

    # S-G 
    plt.plot(d_ncp.index, savgol_filter(d_ncp[var], window_length=15, polyorder=2), label=TYPE[0], c=colors[0], lw=1.5)
    plt.plot(d_npp.index, savgol_filter(d_npp[var], window_length=15, polyorder=2), label=TYPE[1], c=colors[1], lw=1.5)
    plt.plot(d_wued.index, savgol_filter(d_wued[var], window_length=15, polyorder=2), label=TYPE[2], c=colors[2], lw=1.5)
    plt.plot(d_wueh.index, savgol_filter(d_wueh[var], window_length=15, polyorder=2), label=TYPE[3], c=colors[3], lw=1.5)
    plt.plot(d_root_bio.index, savgol_filter(d_root_bio[var], window_length=15, polyorder=2), label=TYPE[4], c=colors[4], lw=1.5)

    ax.text(0.1, 0.95, f'NCP: {np.mean(savgol_filter(d_ncp[var], window_length=15, polyorder=2)):.2f}', transform=ax.transAxes, fontsize=10, fontweight='bold')
    ax.text(0.1, 0.90, f'NPP: {np.mean(savgol_filter(d_npp[var], window_length=15, polyorder=2)):.2f}', transform=ax.transAxes, fontsize=10, fontweight='bold')
    ax.text(0.1, 0.85, f'WUEd: {np.mean(savgol_filter(d_wued[var], window_length=15, polyorder=2)):.2f}', transform=ax.transAxes, fontsize=10, fontweight='bold')
    ax.text(0.1, 0.80, f'WUEh: {np.mean(savgol_filter(d_wueh[var], window_length=15, polyorder=2)):.2f}', transform=ax.transAxes, fontsize=10, fontweight='bold')
    ax.text(0.1, 0.75, f'Root_bio: {np.mean(savgol_filter(d_root_bio[var], window_length=15, polyorder=2)):.2f}', transform=ax.transAxes, fontsize=10, fontweight='bold')
    
    if criteria == True:
        plt.legend(loc='upper right')
    
    plt.ylabel(ylabel, fontsize=12, fontweight='bold')
    plt.title(f'Period: {long_term} year', fontsize=14, fontweight='bold')
    
    # Ensure min and max are calculated correctly
    y_min = 0
    y_max = 8
    
    y_ticks = np.arange(y_min, y_max + 1, 2)

    y_min_bf = -1
    y_max_bf = 11
    
    plt.ylim(y_min_bf, y_max_bf)

    output_dir = f"/Net/Groups/BGI/scratch/jzhou/VOM/EU/Long_Term/Results/Time_Series/{SITENAME}/{var}"
    os.makedirs(output_dir, exist_ok=True)
    filename = f"TS_{long_term}.png"
    plt.savefig(os.path.join(output_dir, filename), format='png', bbox_inches='tight', dpi=300)

    plt.close()

def time_series_daytime(d_ncp, d_npp, d_wued, d_wueh, d_root_bio, var, TYPE, colors, ylabel, long_term, SITENAME, criteria, order):
    
    plt.figure(figsize=(5, 5))
    
    ax = plt.gca()
    ax.text(-0.08, 1.00, order, transform=ax.transAxes, fontsize=14, fontweight='bold')

    # # Original
    # plt.plot(d_ncp.index, d_ncp[var], label=TYPE[0], c=colors[0], lw=1.5)
    # plt.plot(d_npp.index, d_npp[var], label=TYPE[1], c=colors[1], lw=1.5)
    # plt.plot(d_wued.index, d_wued[var], label=TYPE[2], c=colors[2], lw=1.5)
    # plt.plot(d_wueh.index, d_wueh[var], label=TYPE[3], c=colors[3], lw=1.5)
    # plt.plot(d_root_bio.index, d_root_bio[var], label=TYPE[4], c=colors[4], lw=1.5)

    # S-G 
    plt.plot(d_ncp.index, savgol_filter(d_ncp[var], window_length=15, polyorder=2), label=TYPE[0], c=colors[0], lw=1.5)
    plt.plot(d_npp.index, savgol_filter(d_npp[var], window_length=15, polyorder=2), label=TYPE[1], c=colors[1], lw=1.5)
    plt.plot(d_wued.index, savgol_filter(d_wued[var], window_length=15, polyorder=2), label=TYPE[2], c=colors[2], lw=1.5)
    plt.plot(d_wueh.index, savgol_filter(d_wueh[var], window_length=15, polyorder=2), label=TYPE[3], c=colors[3], lw=1.5)
    plt.plot(d_root_bio.index, savgol_filter(d_root_bio[var], window_length=15, polyorder=2), label=TYPE[4], c=colors[4], lw=1.5)

    ax.text(0.1, 0.95, f'NCP: {np.mean(savgol_filter(d_ncp[var], window_length=15, polyorder=2)):.2e}', transform=ax.transAxes, fontsize=10, fontweight='bold')
    ax.text(0.1, 0.90, f'NPP: {np.mean(savgol_filter(d_npp[var], window_length=15, polyorder=2)):.2e}', transform=ax.transAxes, fontsize=10, fontweight='bold')
    ax.text(0.1, 0.85, f'WUEd: {np.mean(savgol_filter(d_wued[var], window_length=15, polyorder=2)):.2e}', transform=ax.transAxes, fontsize=10, fontweight='bold')
    ax.text(0.1, 0.80, f'WUEh: {np.mean(savgol_filter(d_wueh[var], window_length=15, polyorder=2)):.2e}', transform=ax.transAxes, fontsize=10, fontweight='bold')
    ax.text(0.1, 0.75, f'Root_bio: {np.mean(savgol_filter(d_root_bio[var], window_length=15, polyorder=2)):.2e}', transform=ax.transAxes, fontsize=10, fontweight='bold')
    
    if criteria == True:
        plt.legend(loc='upper right')
    
    plt.ylabel(ylabel, fontsize=12, fontweight='bold')
    plt.title(f'Period: {long_term} year', fontsize=14, fontweight='bold')
    
    # Ensure min and max are calculated correctly
    y_min = 0
    y_max = 8
    
    y_ticks = np.arange(y_min, y_max + 1, 2)

    y_min_bf = -1
    y_max_bf = 11
    
    plt.ylim(y_min_bf, y_max_bf)

    output_dir = f"/Net/Groups/BGI/scratch/jzhou/VOM/EU/Long_Term/Results/Time_Series/{SITENAME}/{var}"
    os.makedirs(output_dir, exist_ok=True)
    filename = f"TS_{long_term}.png"
    plt.savefig(os.path.join(output_dir, filename), format='png', bbox_inches='tight', dpi=300)

    plt.close()

def time_series_wueh(d_wued, d_wueh, var, TYPE, colors, ylabel, long_term, SITENAME, criteria, order):
    
    plt.figure(figsize=(5, 5))
    
    ax = plt.gca()
    ax.text(-0.08, 1.00, order, transform=ax.transAxes, fontsize=14, fontweight='bold')

    # # Original
    # plt.plot(d_ncp.index, d_ncp[var], label=TYPE[0], c=colors[0], lw=1.5)
    # plt.plot(d_npp.index, d_npp[var], label=TYPE[1], c=colors[1], lw=1.5)
    # plt.plot(d_wued.index, d_wued[var], label=TYPE[2], c=colors[2], lw=1.5)
    # plt.plot(d_wueh.index, d_wueh[var], label=TYPE[3], c=colors[3], lw=1.5)
    # plt.plot(d_root_bio.index, d_root_bio[var], label=TYPE[4], c=colors[4], lw=1.5)

    # S-G
    plt.plot(d_wued.index, savgol_filter(d_wued[var], window_length=15, polyorder=2), label=TYPE[2], c=colors[2], lw=1.5)
    plt.plot(d_wueh.index, savgol_filter(d_wueh[var], window_length=15, polyorder=2), label=TYPE[3], c=colors[3], lw=1.5)

    ax.text(0.1, 0.85, f'WUEd: {np.mean(savgol_filter(d_wued[var], window_length=15, polyorder=2)):.2e}', transform=ax.transAxes, fontsize=10, fontweight='bold')
    ax.text(0.1, 0.80, f'WUEh: {np.mean(savgol_filter(d_wueh[var], window_length=15, polyorder=2)):.2e}', transform=ax.transAxes, fontsize=10, fontweight='bold')
    
    if criteria == True:
        plt.legend(loc='upper right')
    
    plt.ylabel(ylabel, fontsize=12, fontweight='bold')
    plt.title(f'Period: {long_term} year', fontsize=14, fontweight='bold')
    
    # Ensure min and max are calculated correctly
    y_min = 0
    y_max = 8
    
    y_ticks = np.arange(y_min, y_max + 1, 2)

    y_min_bf = -1
    y_max_bf = 11
    
    plt.ylim(y_min_bf, y_max_bf)

    output_dir = f"/Net/Groups/BGI/scratch/jzhou/VOM/EU/Long_Term/Results/Time_Series/{SITENAME}/{var}"
    os.makedirs(output_dir, exist_ok=True)
    filename = f"TS_{long_term}.png"
    plt.savefig(os.path.join(output_dir, filename), format='png', bbox_inches='tight', dpi=300)

    plt.close()