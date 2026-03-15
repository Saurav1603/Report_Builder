import os
from typing import List


def is_pdf(path: str) -> bool:
    return path.lower().endswith('.pdf')


def is_image(path: str) -> bool:
    return any(path.lower().endswith(ext) for ext in ['.png', '.jpg', '.jpeg', '.tiff', '.bmp'])


def is_csv(path: str) -> bool:
    return path.lower().endswith('.csv') or path.lower().endswith('.xlsx')


def read_file_list(paths: List[str]) -> List[str]:
    """Normalize and return absolute paths for a list of input paths."""
    return [os.path.abspath(p) for p in paths]
