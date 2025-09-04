"""数学运算测试用例"""

def test_addition():
    """测试加法运算"""
    assert 1 + 2 == 3
    assert 0 + 0 == 0
    assert -1 + 1 == 0

def test_subtraction():
    """测试减法运算"""
    assert 5 - 3 == 2
    assert 0 - 0 == 0
    assert 10 - 15 == -5

def test_multiplication():
    """测试乘法运算"""
    assert 2 * 3 == 6
    assert 5 * 0 == 0
    assert -2 * 3 == -6

def test_division():
    """测试除法运算"""
    assert 6 / 3 == 2
    assert 10 / 2 == 5
    
    # 测试除零异常
    try:
        5 / 0
        assert False, "应该抛出除零异常"
    except ZeroDivisionError:
        assert True