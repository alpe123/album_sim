import pandas as pd
from pandas._typing import DtypeArg
from typing import Mapping, Hashable
import os
import sys

from schemas.common import IterationEntry
from schemas.album import PlayerAlbum
import plot_v01 as plt

def main():

    version = "v02"
    source = "202605"

    # Simulation options
    iterations = 10000

    # Debugging
    sim_debug = True
    save_iteration_indices = [iterations] # [1] # [1, iterations]

    # Viz
    plot_charts = True

    # Source of album snippet constants
    source_path = f"data/{source}/"
    path_random = f"{source_path}random.csv"
    path_unique = f"{source_path}unique.csv"
    path_rarity_conversion = f"{source_path}conversion.csv"
    data_types: Mapping[Hashable, DtypeArg] = {
        "key": "string",
        "weight": "int64",
        "count": "string",
        "rarity": "string",
        "scene": "int64",
        "snippet": "int64",
    }
    pd_random = pd.read_csv(path_random, dtype=data_types)
    pd_unique = pd.read_csv(path_unique, dtype=data_types)
    pd_rarity_conversion = pd.read_csv(path_rarity_conversion, dtype={"rarity": "string", "value": "int64"})
    pd_conversion = pd_random[['key', 'rarity']].merge(pd_rarity_conversion, on=['rarity'], how='left')
    pd_conversion = pd_conversion.set_index('key')
    unique_requirement = pd_rarity_conversion.loc[pd_rarity_conversion["rarity"]=="Exchange", "value"].values[0]

    # Path to export simulation results
    save_path = "results/"
    if not os.path.exists(save_path):
        os.makedirs(save_path)
    if not os.path.exists(f"{save_path}{source}/"):
        os.makedirs(f"{save_path}{source}/")

    # Log of snippets chosen
    choice_tracker: list[str] = []

    # Log of simulation analytics
    iteration_data: list[IterationEntry] = []

    # Run simulation iterations
    for iteration in range(iterations):

        # Print progress
        status = f"\rLoading iteration {iteration+1} out of {iterations}. "
        sys.stdout.write(status)
        sys.stdout.flush()

        # Initiate Snippet Album
        player_album = PlayerAlbum(
            df_random=pd_random,
            df_unique=pd_unique,
            df_conversions=pd_conversion,
            unique_requirement=unique_requirement,
            debug=sim_debug,
            )

        # Pick snippets until album is complete
        while not player_album.collection_complete:
            player_album.pick_random()

        # Create a log entry of the completed simulation
        iteration_info = IterationEntry(
            index=iteration+1,
            random_picks=player_album.count_random_picks,
            unique_picks=player_album.count_unique_picks,
        )
        iteration_info.scenes.update(player_album.scene_status)
        iteration_data.append(iteration_info)

        # Save list of snippets picked
        if player_album.debug:
            choice_tracker.extend(player_album.pool_random.item_picks)

        # Save detailed event log for specific iterations
        if player_album.debug and (iteration+1 in save_iteration_indices):
            print("")

            # Export event log
            pd_debug_log = pd.DataFrame([log_entry.model_dump() for log_entry in player_album.debug_log])
            filename = f"{save_path}{source}/{version}_debug_log_it_{iteration+1}.csv"
            pd_debug_log.to_csv(filename, index=False, header=True)
            print(f"Data exported to {filename}")

    # Export pick counts per snippet
    if sim_debug:
        choice_counts = {x: choice_tracker.count(x) for x in set(choice_tracker)}
        pd_choice_counts = pd.Series(choice_counts)
        filename = f"{save_path}{source}/{version}_counts.csv"
        pd_choice_counts.to_frame(name='count').to_csv(filename, index_label='key')
        print(f"Data exported to {filename}")

    # Export main simulation results
    pd_iteration_data = pd.json_normalize([it_entry.model_dump() for it_entry in iteration_data])
    filename = f"{save_path}{source}/{version}_results.csv"
    pd_iteration_data.to_csv(filename, index=False, header=True)
    print(f"Data exported to {filename}")

    # Create result charts
    if plot_charts:
        plt.iteration_history_horizontal(
            title=f"Iteration History - Album {source}",
            save_path=f"{save_path}{source}/",
            filename=f"{version}_iteration_history_horizontal.png",
            data_x=pd_iteration_data['index'],
            data_y=pd_iteration_data['random_picks'],
        )
        plt.iteration_history(
            title=f"Iteration History - Album {source}",
            save_path=f"{save_path}{source}/",
            filename=f"{version}_iteration_history.png",
            data_x=pd_iteration_data['random_picks'],
            data_y=pd_iteration_data['index'],
        )
        plt.iteration_histogram(
            title=f"Iteration Histogram - Album {source}",
            save_path=f"{save_path}{source}/",
            filename=f"{version}_iteration_histogram.png",
            data_x=pd_iteration_data['random_picks'],
        )
        plt.scene_histogram(
            title=f"Scene Histogram - Album {source}",
            save_path=f"{save_path}{source}/",
            filename=f"{version}_scene_histogram.png",
            data_x=pd_iteration_data['random_picks'],
            data_x_plus=pd_iteration_data,
            columns=['unique_picks', 'scenes.scene_1', 'scenes.scene_6', 'scenes.scene_9'],
            column_labels=["Unique Picks", "Scene 1", "Scene 6", "Scene 9"]
        )


if __name__ == "__main__":
    main()