import math
from dataclasses import dataclass


@dataclass
class Finding:
    file_path: str
    line_no: int
    detector: str
    masked_match: str
    entropy: float


def shannon_entropy(value: str) -> float:
    if not value:
        return 0.0
    freq = {ch: value.count(ch) / len(value) for ch in set(value)}
    return -sum(p * math.log2(p) for p in freq.values())


def mask_secret(value: str) -> str:
    if len(value) <= 8:
        return "*" * len(value)
    return f"{value[:4]}...{value[-4:]}"