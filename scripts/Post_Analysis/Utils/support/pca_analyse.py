import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler


def plot_pca_with_enhancements(df, env_columns, figname, title, type_colors, type_col='Type'):
    
    X = df[env_columns].values
    y = df[type_col].values
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    pca = PCA(n_components=len(env_columns))
    X_pca = pca.fit_transform(X_scaled)

    print(pca.explained_variance_ratio_)
    print(np.cumsum(pca.explained_variance_ratio_))


    pca_df = pd.DataFrame({
        'PC1': X_pca[:, 0],
        'PC2': X_pca[:, 1],
        'Type': y
    })
    
    fig, ax = plt.subplots(1, 1, figsize=(8, 8))

    plot_biplot_with_centers(pca_df, ax, pca, X_scaled, env_columns, title, type_colors)
    
    plt.tight_layout()
    
    save_dir = '/Net/Groups/BGI/scratch/jzhou/SINDBAD-RnD-JZ/examples/exp_EEO/Optimality_theory/Figures/OBS_EEO/PCA/'
    os.makedirs(save_dir, exist_ok=True)
    fig_name = os.path.join(save_dir, f"{figname}.svg")
    plt.savefig(fig_name, format='svg', bbox_inches='tight', pad_inches=0.1)
    
    plt.show()
    
    return pca_df, pca


def plot_biplot_with_centers(pca_df, ax, pca, X_scaled, env_columns, title, type_colors):
    
    for type_name in pca_df['Type'].unique():
        type_data = pca_df[pca_df['Type'] == type_name]
        ax.scatter(type_data['PC1'], type_data['PC2'], 
                  c=type_colors.get(type_name, 'gray'),
                  s=60, alpha=0.6, label=type_name,
                  edgecolors='k', linewidth=0.5, zorder=2)
    
    for type_name in pca_df['Type'].unique():
        type_data = pca_df[pca_df['Type'] == type_name]
        if len(type_data) > 0:
            center_pc1 = type_data['PC1'].mean()
            center_pc2 = type_data['PC2'].mean()
            ax.scatter(center_pc1, center_pc2, 
                      s=300, marker='*', color=type_colors.get(type_name, 'gray'),
                      edgecolors='k',
                      linewidth=1.5, zorder=5, label='Center of Types' if type_name=='Type1' else "")
    
    # loadings = pca.components_.T * np.sqrt(pca.explained_variance_)

    loadings = (
        pca.components_.T[:, :2]
        * np.sqrt(pca.explained_variance_[:2])
    )

    
    scale_factor = 2
    
    for i, (pc1, pc2) in enumerate(loadings):
        ax.arrow(0, 0, pc1 * scale_factor, pc2 * scale_factor, 
                head_width=0.2, head_length=0.2, lw=2,
                fc='darkred', ec='darkred', zorder=4)
        
        ax.text(pc1 * scale_factor * 1.1, pc2 * scale_factor * 1.1,
               env_columns[i], color='darkred', fontsize=14,
               ha='center', va='center', zorder=4,
               bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.7))
    
    ax.set_xlabel(f'PC1 ({pca.explained_variance_ratio_[0]*100:.1f}%)', fontsize=16, fontweight='bold')
    ax.set_ylabel(f'PC2 ({pca.explained_variance_ratio_[1]*100:.1f}%)', fontsize=16, fontweight='bold')
    ax.set_title(title, fontsize=16, fontweight='bold')
    ax.axhline(y=0, color='k', linestyle='-')
    ax.axvline(x=0, color='k', linestyle='-')
    ax.grid(True, alpha=0.3)
    ax.set_xlim(-4, 4)
    ax.set_ylim(-4, 4)

    ax.tick_params(axis='both', which='major', labelsize=14, width=2, length=6)
    ax.legend(loc='best', fontsize=14)
    
    add_center_coordinates_table(ax, pca_df)
    # add_loadings_table(ax, pca, env_columns)

def add_center_coordinates_table(ax, pca_df):

    type_centers = pca_df.groupby('Type')[['PC1', 'PC2']].mean()
    type_counts = pca_df['Type'].value_counts()
    
    table_text = "Type Centers (PC1, PC2):\n"
    for type_name in sorted(type_centers.index):
        pc1, pc2 = type_centers.loc[type_name]
        count = type_counts.get(type_name, 0)
        table_text += f'{type_name}: ({pc1:.3f}, {pc2:.3f}) n={count}\n'

    props = dict(boxstyle='round', facecolor='lightblue', alpha=0.85,
                edgecolor='blue', linewidth=2)
    ax.text(0.02, 0.02, table_text, transform=ax.transAxes, 
           fontsize=14, fontweight='bold',
           verticalalignment='bottom', bbox=props)

def add_loadings_table(ax, pca, env_columns):

    loadings_df = pd.DataFrame(
        pca.components_.T,
        columns=[f'PC{i+1}' for i in range(pca.n_components_)],
        index=env_columns
    )
    
    loadings_df['PC1_contrib'] = loadings_df['PC1']**2
    loadings_df['PC2_contrib'] = loadings_df['PC2']**2
    
    pc1_important = loadings_df.nlargest(3, 'PC1_contrib').index.tolist()
    pc2_important = loadings_df.nlargest(3, 'PC2_contrib').index.tolist()

    table_text = "Key Drivers:\n"
    table_text += "PC1: " + ", ".join(pc1_important) + "\n"
    table_text += "PC2: " + ", ".join(pc2_important)
    
    props = dict(boxstyle='round', facecolor='lightgreen', alpha=0.85,
                edgecolor='green', linewidth=2)
    ax.text(0.98, 0.98, table_text, transform=ax.transAxes, 
           fontsize=14, fontweight='bold',
           verticalalignment='top', horizontalalignment='right',
           bbox=props)
    