import pandas as pd
from pandas._typing import DtypeArg
import random
from pydantic import BaseModel
from typing import Mapping, Hashable
from enum import Enum
import os


class Rarity(Enum):
    COMMON = 'COMMON'
    RARE = 'RARE'
    EPIC = 'EPIC'
    LEGENDARY = 'LEGENDARY'


class IterationEntry(BaseModel):
    index: int
    random_picks: int
    unique_picks: int
    scenes: dict[str, int] = {}


class LogEntry(BaseModel):
            
    event: str | None = None
    context: str | None = None
    count_found: int | None = None
    unique_progress: int | None = None
    count_random: int | None = None
    count_unique: int | None = None


class ItemPool(BaseModel):

    items: list[str]
    weights: list[int]
    items_out: list[str] = []
    item_picks: list[str] = []

    def pick_item(self) -> str:
        choice: str = random.choices(self.items, weights=self.weights, k=1)[0]
        self.item_picks.append(choice)
        return choice

    def remove_item(self, item: str):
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


class PlayerAlbum(BaseModel):

    df_random: pd.DataFrame
    df_unique: pd.DataFrame
    conversions: dict[str, int]

    unique_requirement: int = 5
    debug: bool = False 

    debug_log: list[LogEntry] = []

    def start_album(self):
        
        self.pool_random = ItemPool(items=self.df_random['key'].to_list(), weights=self.df_random['weight'].to_list())
        self.pool_unique = ItemPool(items=self.df_unique['key'].to_list(), weights=self.df_unique['weight'].to_list())
        self.snippet_scenes = dict(self.df_random[['key', 'scene']].to_records(index=False))
        self.snippets_found: list[str] = []
        self.last_find: str | None = None
        self.count_total: int = len(self.df_random)
        self.count_found: int = 0
        self.unique_progress: int = 0
        self.count_random_picks: int = 0
        self.count_unique_picks: int = 0
        self.collection_complete: bool = False
        self.scene_lists: dict[int, list[str]] = {}
        self.scene_status: dict[str, int] = {}

        scene_ids = self.df_random['scene'].unique()
        for scene_id in scene_ids:
            mask_scene: pd.Series = (self.df_random['scene'] == scene_id)
            snippets: pd.Series = self.df_random.loc[mask_scene, 'key']
            self.scene_lists.update({scene_id: snippets.to_list()})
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

    def find_snippet(self, item: str):
        self.pool_unique.remove_item(item)
        self.snippets_found.append(item)
        self.last_find = item
        self.count_found += 1
        self.scene_progress(item)
        self.collection_check()

    def collection_check(self):
        if self.count_found == self.count_total:
            self.collection_complete = True

    def scene_progress(self, item: str):
        scene_id = self.snippet_scenes[item]
        self.scene_lists[scene_id].remove(item)
        if len(self.scene_lists[scene_id]) == 0:
            self.scene_status.update({f"scene_{scene_id}": self.count_random_picks})
            self.log_event(event="scene_complete", context=f"scene_{scene_id}")

    def log_event(self, event: str | None = None, context: str | None = None):
        self.debug_log.append(LogEntry(
            event=event,
            context=context,
            count_found=self.count_found,
            unique_progress=self.unique_progress,
            count_random=self.count_random_picks,
            count_unique=self.count_unique_picks,
        ))


if __name__ == "__main__":

    version = "v02"
    source_path = "202603/"
    path_random = f"{source_path}random.csv"
    path_unique = f"{source_path}unique.csv"

    iterations = 1000
    sim_debug = True

    save_path = "results/"
    if not os.path.exists(save_path):
        os.makedirs(save_path)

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

    conversion_rates: dict[Rarity, int] = {
        Rarity('common'): 2,
        Rarity('rare'): 3,
        Rarity('epic'): 4,
        Rarity('legendary'): 5,
    }

    dupe_conversions = dict(zip(pd_random["key"], pd_random["rarity"].map(conversion_rates)))

    choice_tracker: list[str] = []
    iteration_data: list[IterationEntry] = []
    for iteration in range(iterations):

        player_album = PlayerAlbum(
            df_random=pd_random,
            df_unique=pd_unique,
            conversions=dupe_conversions,
            debug=sim_debug
            )
        player_album.start_album()

        while not player_album.collection_complete:
            player_album.pick_random()

        iteration_info = IterationEntry(
            index=iteration+1,
            random_picks=player_album.count_random_picks,
            unique_picks=player_album.count_unique_picks,
        )

        iteration_info.scenes.update(player_album.scene_status)
        iteration_data.append(iteration_info)

        if player_album.debug:
            choice_tracker.extend(player_album.pool_random.item_picks)

        if player_album.debug and (iteration == iterations-1):
            pd_debug_log = pd.DataFrame([log_entry.model_dump() for log_entry in player_album.debug_log])
            filename = f"{save_path}{version}_debug_log.csv"
            pd_debug_log.to_csv(filename, index=False, header=True)

            choice_counts = {x: choice_tracker.count(x) for x in set(choice_tracker)}
            pd_choice_counts = pd.Series(choice_counts)
            filename = f"{save_path}{version}_counts.csv"
            pd_choice_counts.to_frame(name='count').to_csv(filename, index_label='key')

    pd_iteration_data = pd.DataFrame(iteration_data)
    filename = f"{save_path}{version}_results.csv"
    pd_iteration_data.to_csv(filename, index=False, header=True)
