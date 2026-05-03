import pandas as pd

from schemas.common import LogEntry
from schemas.item_pool import ItemPool


class PlayerAlbum:
    """
    Dynamic model of Clash Royale Album Collection.

    Args:
        df_random: Snippet specs for random pulls, which allow duplicates.
        df_unique: Snippet specs for unique pulls, which exclude duplicates.
        df_conversions: Duplicate snippet conversion values.
        unique_requirement: Cost to trigger a unique pull.
        debug: Option to save simulation logs.

    Attributes:
        pool_random: Item Pool of random snippets.
        pool_unique: Item Pool of unique snippets.
        snippet_scenes: dict(Snippet -> Scene).
        conversions: dict(Snippet -> Conversion value).
        unique_requirement: Cost to trigger a unique pull.
        debug: Option to save simulation logs.
        snippets_found: List of found snippets.
        last_find: Last snippet found.
        count_total: Total amount of snippets to complete the album.
        count_found: Counter of snippets found.
        unique_progress: Pity currency for unique snippets.
        count_random_picks: Counter of random snippets pulled.
        count_unique_picks: Counter of unique snippets pulled.
        collection_complete: Is collection complete status.
        scene_lists: Dictionary of remaining snippets per scene.
        scene_status: Is scene complete status.
        debug_log: List of log events.
    """

    def __init__(
            self,
            df_random: pd.DataFrame,
            df_unique: pd.DataFrame,
            df_conversions: pd.DataFrame,
            unique_requirement: int = 5,
            debug: bool = False,
            ):

        self.pool_random = ItemPool(items=df_random['key'].to_list(), weights=df_random['weight'].to_list())
        self.pool_unique = ItemPool(items=df_unique['key'].to_list(), weights=df_unique['weight'].to_list())

        self.snippet_scenes = dict(df_random[['key', 'scene']].to_records(index=False))
        self.conversions = df_conversions['value'].to_dict()
        self.unique_requirement = unique_requirement

        self.debug = debug

        self.snippets_found: list[str] = []
        self.last_find: str | None = None
        self.count_total: int = len(df_random)
        self.count_found: int = 0
        self.unique_progress: int = 0
        self.count_random_picks: int = 0
        self.count_unique_picks: int = 0
        self.collection_complete: bool = False
        self.scene_lists: dict[int, list[str]] = {}
        self.scene_status: dict[str, int] = {}
        self.debug_log: list[LogEntry] = []

        # Fill scenes with remaining snippets
        scene_ids = df_random['scene'].unique()
        for scene_id in scene_ids:
            mask_scene: pd.Series = (df_random['scene'] == scene_id)
            snippets: pd.Series = df_random.loc[mask_scene, 'key']
            self.scene_lists.update({scene_id: snippets.to_list()})
            self.scene_status.update({f"scene_{scene_id}": 0})

    def pick_random(self):
        """Trigger a random snippet pick."""
        self.count_random_picks += 1
        random_snippet = self.pool_random.pick_item()

        # Snippet is new
        if random_snippet in self.pool_unique.items:
            self.find_snippet(random_snippet)
            if self.debug:
                self.log_event(event="random_pick", context=random_snippet)

        # Snippet is duplicate
        else:
            # Manage duplicate conversion
            conversion_value = self.conversions.get(random_snippet, 0)
            self.unique_progress += conversion_value
            self.log_event(event="duplicate", context=random_snippet)
            # Exchange unique progress for unique pick
            if self.unique_progress >= self.unique_requirement:
                self.unique_progress -= self.unique_requirement
                self.pick_unique()

    def pick_unique(self):
        """Trigger a unique snippet pick."""
        self.count_unique_picks += 1
        unique_snippet = self.pool_unique.pick_item()
        self.log_event(event="unique_pick", context=unique_snippet)
        self.find_snippet(unique_snippet)

    def find_snippet(self, item: str):
        """Manage a newly found snippet."""
        self.pool_unique.remove_item(item)
        self.snippets_found.append(item)
        self.last_find = item
        self.count_found += 1
        self.scene_progress(item)
        self.collection_check()

    def collection_check(self):
        """Check completion status of album."""
        if self.count_found == self.count_total:
            self.collection_complete = True

    def scene_progress(self, item: str):
        """Update album progress."""
        scene_id = self.snippet_scenes[item]
        self.scene_lists[scene_id].remove(item)
        # Log scene completion details
        if len(self.scene_lists[scene_id]) == 0:
            self.scene_status.update({f"scene_{scene_id}": self.count_random_picks})
            self.log_event(event="scene_complete", context=f"scene_{scene_id}")

    def log_event(self, event: str | None = None, context: str | None = None):
        """Event logger."""
        self.debug_log.append(LogEntry(
            event=event,
            context=context,
            count_found=self.count_found,
            unique_progress=self.unique_progress,
            count_random=self.count_random_picks,
            count_unique=self.count_unique_picks,
        ))
