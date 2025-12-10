import pytest
from src.acting_clone.utils import geometry

def test_get_gradient_color_red():
    # t=0 -> hue 0 -> Red
    # Logic: 
    # hue = 0
    # c = 1
    # x = 1 * (1 - abs(0 - 1)) = 0
    # r,g,b = 1, 0, 0
    # -> 255, 0, 0
    color = geometry.get_gradient_color(0)
    assert color == (255, 0, 0)

def test_get_gradient_color_green():
    # t=1 -> hue 120 -> Green
    # hue=120
    # 120 <= hue < 180
    # r,g,b = 0, c, x -> 0, 1, 0
    color = geometry.get_gradient_color(1)
    # Note: hue calculation is (t*120)%360.
    # If t=1, hue=120. Logic checks 120<=hue<180? Yes.
    assert color == (0, 255, 0)

def test_get_gradient_color_blue():
    # t=2 -> hue 240 -> Blue
    color = geometry.get_gradient_color(2)
    assert color == (0, 0, 255)

def test_map_range():
    val = geometry.map_range(5, 0, 10, 0, 100)
    assert val == 50.0
