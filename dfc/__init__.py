"""Dynamic File Compression utility."""
from .core import compress, decompress, verify
from .dicttrain import train_dict
from .strategy import Plan, choose

__all__ = ["compress", "decompress", "verify", "train_dict", "choose", "Plan"]
