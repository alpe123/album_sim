import random
from pydantic import BaseModel


class ItemPool(BaseModel):
    """
    Item pool manager.

    Args:
        items: List of items.
        weights: List of item weights.

    Attributes:
        items: List of items remaining in active pool.
        weights: List of item wights remaining in active pool.
        items_out: Items removed from the active pool.
        item_picks: Item weights removed from the active pool.
    """

    items: list[str]
    weights: list[int]

    items_out: list[str] = []
    item_picks: list[str] = []

    def pick_item(self) -> str:
        """Select a random item from active pool."""
        choice: str = random.choices(self.items, weights=self.weights, k=1)[0]
        self.item_picks.append(choice)
        return choice

    def remove_item(self, item: str):
        """Remove item from pool."""
        idx = self.items.index(item)
        self.items_out.append(item)
        self.items.pop(idx)
        self.weights.pop(idx)
        return True

    def empty_check(self):
        """Check if active pool is empty."""
        if len(self.items) == 0:
            return True
        else:
            return False