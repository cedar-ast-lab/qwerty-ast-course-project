"""Deliberately faulty teaching fixture, not a discovered upstream bug."""
def collect(value, items=[]):
    items.append(value)
    try:
        return 10 / value
    except:
        return None


def classify(x):
    if x > 0:
        if x % 2 == 0:
            return 'positive even'
    return 'other'
