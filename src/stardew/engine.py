from collections import Counter
from typing import Tuple, Set, Annotated, List
from pydantic import BaseModel, Field

import yaml

class ConfigHarvest(BaseModel):
    day: Annotated[int, Field(strict=True, frozen=True, min=1)]
    key: Annotated[str, Field(strict=True, frozen=True, min_length=1, max_length=1)]
    farming_level: Annotated[int, Field(strict=True, frozen=True, min=0, max=10)]
    fertilizer_level: Annotated[int, Field(strict=True, frozen=True, min=0, max=2)]

class ConfigScanRange(BaseModel):
    x_min: Annotated[int, Field(strict=True, frozen=True, max=0)]
    x_max: Annotated[int, Field(strict=True, frozen=True, min=0)]
    y_min: Annotated[int, Field(strict=True, frozen=True, max=0)]
    y_max: Annotated[int, Field(strict=True, frozen=True, min=0)]

class Config(BaseModel):
    parsnip_harvest: Annotated[ConfigHarvest, Field(strict=True, frozen=True)]
    scan_range: Annotated[ConfigScanRange, Field(strict=True, frozen=True)]
    target_harvests: Annotated[List[ConfigHarvest], Field(strict=True, frozen=True, min_length=1)]

    @classmethod
    def config(cls, file):
        return Config(**yaml.safe_load(file))

def is_gold(
    x: int,
    y: int,
    harvest: ConfigHarvest,
    game_id = 522420296,
    call_1_intercept = 0.726243269967959,
    call_1_offset = 0.522425314189133
) -> bool:
  """Determines whether a given tile will produce a gold quality crop using the given day, fertilizer and farming level

  Args:
      x (int): The x coordinate to check
      y (int): The y coordinate to check
      harvest (ConfigHarvest): The harvest config containing the day, fertilizer level and farming level
      game_id (int): The game seed
      call_1_intercept: magic number
      call_1_offset: magic number

  Returns:
      bool: True if the given tile will produce a gold quality crop on the given day with given fertilizer and farming
      levels, False otherwise
  """
  num3 = 0.2 * (harvest.farming_level / 10) + 0.2 * harvest.fertilizer_level * (harvest.farming_level + 2) / 12 + 0.01
  return ((abs(game_id + harvest.day + y* 11 + x * 7) * call_1_offset + call_1_intercept) % 1) < num3


def find_gold_spots(harvest: ConfigHarvest) -> Set[Tuple[int, int]]:
    return { (x, y) for y in range(100, 300) for x in range(100, 300) if is_gold(x=x, y=y, harvest=harvest) }


def find_relative_gold_spots(
    gold_spots: Set[Tuple[int, int]],
    harvest: ConfigHarvest,
    scan_range: ConfigScanRange
) -> Set[Tuple[int, int]]:
    odds = Counter()

    for x, y in gold_spots:
        for y_offset in range(scan_range.y_min, scan_range.y_max + 1):
            for x_offset in range(scan_range.x_min, scan_range.x_max + 1):
                if is_gold(x=x+x_offset, y=y+y_offset, harvest=harvest):
                    odds[(x_offset, y_offset)] += 1

    return { k for k, v in odds.items() if v == len(gold_spots) }


def report(config: Config):
    gold_spots = find_gold_spots(config.parsnip_harvest)

    target_results = {}

    for target_harvest in config.target_harvests:
        target_results |= {
            tup: target_harvest.key
            for tup in find_relative_gold_spots(gold_spots=gold_spots, harvest=target_harvest, scan_range=config.scan_range)
        }

    for y in range(config.scan_range.y_min, config.scan_range.y_max + 1):
        row = ""
        for x in range(config.scan_range.x_min, config.scan_range.x_max + 1):
            if x == y == 0:
              row += config.parsnip_harvest.key
            elif (x, y) in target_results:
              row += target_results[(x, y)]
            else:
              row += "~"

        print(row)
