import pandas as pd
import random


class ItemPool:

    def __init__(self, items: list, weights: list):
        self.items = items
        self.weights = weights
        self.items_out = []
        self.item_picks = []

    def pick_item(self):
        choice = random.choices(self.items, weights=self.weights, k=1)[0]
        self.item_picks.append(choice)
        return choice

    def remove_item(self, item):
        idx = self.items.index(item)
        self.items_out.append(item)
        self.items.pop(idx)
        self.weights.pop(idx)
        return True

    def empty_check(self):
        if len(self.items) == 0:
            return True
        else:
            return False


class PlayerAlbum:

    def __init__(self, df_random: pd.DataFrame, df_unique: pd.DataFrame, conversions: dict, unique_requirement: int = 5, debug: bool = False):
        self.pool_random = ItemPool(items=df_random['key'].to_list(), weights=df_random['weight'].to_list())
        self.pool_unique = ItemPool(items=df_unique['key'].to_list(), weights=df_unique['weight'].to_list())
        self.snippet_scenes = dict(df_random[['key', 'scene']].to_records(index=False))
        self.conversions = conversions
        self.snippets_found = []
        self.last_find = None
        self.count_total = len(df_random)
        self.count_found = 0
        self.unique_requirement = unique_requirement
        self.unique_progress = 0
        self.count_random_picks = 0
        self.count_unique_picks = 0
        self.collection_complete = False
        self.scene_lists = {}
        self.scene_status = {}
        self.debug = debug
        self.debug_log = []

        scene_ids = df_random['scene'].unique()
        for scene_id in scene_ids:
            snippets = df_random.loc[df_random['scene'] == scene_id, 'key'].to_list()
            self.scene_lists.update({scene_id: snippets})
            self.scene_status.update({f"scene_{scene_id}": 0})

    def pick_random(self):
        self.count_random_picks += 1
        random_snippet = self.pool_random.pick_item()
        if random_snippet in self.pool_unique.items:
            self.find_snippet(random_snippet)
            if self.debug:
                self.log_event(event="random_pick", context=random_snippet)
        else:
            conversion_value = self.conversions.get(random_snippet, 0)
            self.unique_progress += conversion_value
            self.log_event(event="duplicate", context=random_snippet)
            if self.unique_progress >= self.unique_requirement:
                self.unique_progress -= self.unique_requirement
                self.pick_unique()

    def pick_unique(self):
        self.count_unique_picks += 1
        unique_snippet = self.pool_unique.pick_item()
        self.log_event(event="unique_pick", context=unique_snippet)
        self.find_snippet(unique_snippet)

    def find_snippet(self, item):
        self.pool_unique.remove_item(item)
        self.snippets_found.append(item)
        self.last_find = item
        self.count_found += 1
        self.scene_progress(item)
        self.collection_check()

    def collection_check(self):
        if self.count_found == self.count_total:
            self.collection_complete = True

    def scene_progress(self, item):
        scene_id = self.snippet_scenes[item]
        self.scene_lists[scene_id].remove(item)
        if len(self.scene_lists[scene_id]) == 0:
            self.scene_status.update({f"scene_{scene_id}": self.count_random_picks})
            self.log_event(event="scene_complete", context=f"scene_{scene_id}")

    def log_event(self, event: str = None, context: str = None):
        self.debug_log.append({
            "event": event,
            "context": context,
            "count_found": self.count_found,
            "unique_progress": self.unique_progress,
            "count_random": self.count_random_picks,
            "count_unique": self.count_unique_picks,
        })


if __name__ == "__main__":

    path_random = "2026q1 - album_sim_20260220_random (2).csv"
    path_unique = "2026q1 - album_sim_20260220_unique (2).csv"

    iterations = 1000
    sim_debug = True

    data_types = {
        "key": str,
        "weight": int,
        "count": str,
        "rarity": str,
        "scene": int,
        "snippet": int,
    }

    pd_random = pd.read_csv(path_random, dtype=data_types)
    pd_unique = pd.read_csv(path_unique, dtype=data_types)

    conversion_rates = {
        "Common": 2,
        "Rare": 3,
        "Epic": 4,
        "Legendary": 5,
    }

    dupe_conversions = dict(zip(pd_random["key"], pd_random["rarity"].map(conversion_rates)))

    choice_tracker = []
    iteration_data = []
    player_album = None
    for iteration in range(iterations):

        player_album = PlayerAlbum(df_random=pd_random, df_unique=pd_unique, conversions=dupe_conversions, debug=sim_debug)

        while not player_album.collection_complete:
            player_album.pick_random()

        iteration_info = {
            "index": iteration + 1,
            "random_picks": player_album.count_random_picks,
            "unique_picks": player_album.count_unique_picks,
        }
        iteration_info.update(player_album.scene_status)
        iteration_data.append(iteration_info)

        if player_album.debug:
            choice_tracker.extend(player_album.pool_random.item_picks)

    if sim_debug:
        pd_debug_log = pd.DataFrame(player_album.debug_log)
        filename = f"album_sim_20260220_v1_debug_log.csv"
        pd_debug_log.to_csv(filename, index=False, header=True)

        choice_counts = {x: choice_tracker.count(x) for x in set(choice_tracker)}
        pd_choice_counts = pd.Series(choice_counts)
        filename = f"album_sim_20260220_v1_counts.csv"
        pd_choice_counts.to_frame(name='count').to_csv(filename, index_label='key')

    pd_iteration_data = pd.DataFrame(iteration_data)
    filename = f"album_sim_20260220_v1.csv"
    pd_iteration_data.to_csv(filename, index=False, header=True)
