import pandas as pd
import matplotlib.pyplot as plt # type: ignore[import-untyped]
import math
import matplotlib.cm as cm
import numpy as np

def iteration_history_horizontal(
        title: str,
        save_path: str,
        filename: str,
        data_x: pd.Series,
        data_y: pd.Series,
        ):

    fig, ax = plt.subplots(figsize=(10, 6))
    x_limit_left = 0
    x_limit_right = data_x.max()
    ax.set_xlim([x_limit_left, x_limit_right])
    y_limit_up = int(math.ceil(data_y.max()*1.2 / 100.0)) * 100
    y_limit_down = 0
    ax.set_ylim([y_limit_down, y_limit_up])
    ax.scatter(data_x, data_y, marker='o', alpha=0.5, zorder=1)

    data_y_mean = data_y.rolling(window=round(len(data_x)/50), min_periods=0, center=True).mean()
    ax.plot(data_x, data_y_mean, zorder=2, linewidth=4, color="black")
    ax.axhline(y=data_y.min(), linestyle="--", color="black")
    ax.axhline(y=data_y.max(), linestyle="--", color="black")

    text_box = '\n'.join((
        r'$\mathrm{Iterations}=%.0f$' % (len(data_x), ),
        r'$\mu=%.2f$' % (data_y.mean(), ),
        r'$\mathrm{Median}=%.2f$' % (data_y.median(), ),
        r'$\sigma=%.2f$' % (data_y.std(), ),
        r'$\mathrm{Min}=%.0f$' % (data_y.min(), ),
        r'$\mathrm{Max}=%.0f$' % (data_y.max(), ),
    ))
    text_props = dict(boxstyle='round', facecolor='wheat', alpha=0.5)
    ax.text(0.05, 0.05, text_box, transform=ax.transAxes, fontsize=14, verticalalignment='bottom', bbox=text_props)

    ax.set_title(title)
    ax.set_xlabel('Iterations')
    ax.set_ylabel('Random Picks')
    ax.grid(True)

    filename = f'{save_path}{filename}'
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    print(f"Saved chart to {filename}")
    plt.close()


def iteration_history(
        title: str,
        save_path: str,
        filename: str,
        data_x: pd.Series,
        data_y: pd.Series,
        ):

    fig, ax = plt.subplots(figsize=(10, 6))
    x_limit_left = 0
    x_limit_right = int(math.ceil(data_x.max()*1.2 / 100.0)) * 100
    ax.set_xlim([x_limit_left, x_limit_right])
    y_limit_up = data_y.max()
    y_limit_down = 0
    ax.set_ylim([y_limit_down, y_limit_up])
    ax.scatter(data_x, data_y, marker='o', alpha=0.5, zorder=1)

    data_x_mean = data_x.rolling(window=round(len(data_y)/50), min_periods=0, center=True).mean()
    ax.plot(data_x_mean, data_y, zorder=2, linewidth=4, color="black")
    ax.axvline(x=data_x.min(), linestyle="--", color="black")
    ax.axvline(x=data_x.max(), linestyle="--", color="black")

    text_box = '\n'.join((
        r'$\mathrm{Iterations}=%.0f$' % (len(data_y), ),
        r'$\mu=%.2f$' % (data_x.mean(), ),
        r'$\mathrm{Median}=%.2f$' % (data_x.median(), ),
        r'$\sigma=%.2f$' % (data_x.std(), ),
        r'$\mathrm{Min}=%.0f$' % (data_x.min(), ),
        r'$\mathrm{Max}=%.0f$' % (data_x.max(), ),
    ))
    text_props = dict(boxstyle='round', facecolor='wheat', alpha=0.5)
    ax.text(0.05, 0.05, text_box, transform=ax.transAxes, fontsize=14, verticalalignment='bottom', bbox=text_props)

    ax.set_title(title)
    ax.set_ylabel('Iterations')
    ax.set_xlabel('Random Picks')
    ax.grid(True)

    filename = f'{save_path}{filename}'
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    print(f"Saved chart to {filename}")
    plt.close()


def iteration_histogram(
        title: str,
        save_path: str,
        filename: str,
        data_x: pd.Series,
        ):

    fig, ax = plt.subplots(figsize=(10, 6))
    x_limit_left = 0
    x_limit_right = int(math.ceil(data_x.max()*1.2 / 100.0)) * 100
    ax.set_xlim([x_limit_left, x_limit_right])

    data_x_hist = data_x.value_counts().reindex(range(x_limit_left, x_limit_right + 1), fill_value=0)
    ax.plot(data_x_hist.index, data_x_hist.values)
    ax.fill_between(data_x_hist.index, data_x_hist.values, alpha=0.3)

    ax.axvline(x=data_x.min(), linestyle="--", color="black")
    ax.axvline(x=data_x.max(), linestyle="--", color="black")
    ax.axvline(x=data_x.mean(), linestyle="-", color="black", linewidth=4)

    y_limit_up = int(math.ceil(data_x_hist.values.max()*1.1 / 100.0)) * 100
    y_limit_down = 0
    ax.set_ylim([y_limit_down, y_limit_up])

    text_label = '\n'.join((
            r'$\mu=%.0f$' % (data_x.mean(), ),
        ))
    ax.text(
            data_x.mean(), 0.92, text_label,
            transform=ax.get_xaxis_transform(),
            ha="center", va="top",
            fontsize=9, color="black", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="black", alpha=1),
        )

    text_box = '\n'.join((
        r'$\mathrm{Iterations}=%.0f$' % (len(data_x), ),
        r'$\mu=%.2f$' % (data_x.mean(), ),
        r'$\mathrm{Median}=%.2f$' % (data_x.median(), ),
        r'$\sigma=%.2f$' % (data_x.std(), ),
        r'$\mathrm{Min}=%.0f$' % (data_x.min(), ),
        r'$\mathrm{Max}=%.0f$' % (data_x.max(), ),
    ))
    text_props = dict(boxstyle='round', facecolor='wheat', alpha=0.5)
    ax.text(0.05, 0.05, text_box, transform=ax.transAxes, fontsize=14, verticalalignment='bottom', bbox=text_props)

    ax.set_title(title)
    ax.set_ylabel('Iteration Counts')
    ax.set_xlabel('Random Picks')
    ax.grid(True)

    filename = f'{save_path}{filename}'
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    print(f"Saved chart to {filename}")
    plt.close()


def scene_histogram(
        title: str,
        save_path: str,
        filename: str,
        data_x: pd.Series,
        data_x_plus: pd.DataFrame,
        columns: list[str],
        column_labels: list[str],
        ):

    fig, ax = plt.subplots(figsize=(10, 6))
    x_limit_left = 0
    x_limit_right = int(math.ceil(data_x.max()*1.2 / 100.0)) * 100
    ax.set_xlim([x_limit_left, x_limit_right])

    data_x_hist = data_x.value_counts().reindex(range(x_limit_left, x_limit_right + 1), fill_value=0)
    ax.scatter(data_x_hist.index, data_x_hist.values, marker='o', alpha=0.5, zorder=1, color="black")
    data_x_mean = data_x_hist.rolling(window=5, min_periods=0, center=True).mean()
    ax.plot(data_x_mean.index, data_x_mean.values, label='Random Picks', color="black")
    ax.fill_between(data_x_mean.index, data_x_mean.values, alpha=0.1, color="black")
    ax.axvline(x=data_x.mean(), linestyle="--", color="black")
    text_label = '\n'.join((
            r'$\mu=%.0f$' % (data_x.mean(), ),
        ))
    ax.text(
            data_x.mean(), 0.92, text_label,
            transform=ax.get_xaxis_transform(),
            ha="center", va="top",
            fontsize=9, color="black", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="black", alpha=1),
        )
    y_max = data_x_hist.values.max()

    cmap = cm.get_cmap('tab10')
    colors = [cmap(i) for i in np.linspace(0, 1, len(columns))]
    for index, scene_key in enumerate(columns):
        try:
            data_x = data_x_plus[scene_key]
            data_x_hist = data_x.value_counts().reindex(range(x_limit_left, x_limit_right + 1), fill_value=0)
            ax.scatter(data_x_hist.index, data_x_hist.values, marker='o', alpha=0.5, zorder=1, color=colors[index])
            data_x_mean = data_x_hist.rolling(window=5, min_periods=0, center=True).mean()
            ax.plot(data_x_mean.index, data_x_mean.values, label=column_labels[index], color=colors[index])
            ax.fill_between(data_x_mean.index, data_x_mean.values, alpha=0.3, color=colors[index])
            ax.axvline(x=data_x.mean(), linestyle="--", color=colors[index])
            text_label = '\n'.join((
                r'$\mu=%.0f$' % (data_x.mean(), ),
            ))
            ax.text(
                data_x.mean(), 0.98, text_label,
                transform=ax.get_xaxis_transform(),
                ha="center", va="top",
                fontsize=9, color=colors[index], fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor=colors[index], alpha=1),
            )
            y_max = max(y_max, data_x_hist.values.max())
        except KeyError:
            print(f"The column {column_labels[index]} ({scene_key}) wan't found.")

    y_limit_up = int(math.ceil(y_max*1.1 / 100.0)) * 100
    y_limit_down = 0
    ax.set_ylim([y_limit_down, y_limit_up])

    ax.set_title(title)
    ax.set_ylabel('Iteration Counts')
    ax.set_xlabel('Picks')
    ax.legend()
    ax.grid(True)

    filename = f'{save_path}{filename}'
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    print(f"Saved chart to {filename}")
    plt.close()