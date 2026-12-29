"""Refactored counterpart of the teaching fixture."""
def collect(value, items=None):
    if items is None:
        items = []
    items.append(value)
    try:
        return 10 / value
    except ZeroDivisionError:
        return None


def classify(x):
    return 'positive even' if x > 0 and x % 2 == 0 else 'other'
