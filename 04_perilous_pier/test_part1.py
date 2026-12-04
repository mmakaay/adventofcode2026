import pytest
from part1 import find_best_program_length

@pytest.mark.parametrize("barcode,expected", [
    ("rgbrgbrgbr", 3),
    ("?rv", 2),
    ("?rv", 2),
    ("o??v???y", 5),
    ("??bg?v??", 4), 
    ("??b?????", 1),
    ("???", 1),
])
def test_barcode_completion(barcode: str, expected: str):
    assert find_best_program_length(barcode) == expected

