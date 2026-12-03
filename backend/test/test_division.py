import pytest
def divise(a,b):
    if b == 0:
        b = 1
    return a/b

def test_divise():
    assert divise(1,1) == 1
    assert divise(1,0.5) ==  2
    with pytest.raises(ZeroDivisionError):
        divise(1,0)