from dataclasses import dataclass
from enum import Enum


class AssetType(Enum):
    CAD = 1


@dataclass
class Asset:
    uuid: str
    name: str
    file_path: str
    asset_type: AssetType
    is_favorite: bool
