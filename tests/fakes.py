"""Hand-built charts for rule tests: place grahas exactly where a rule needs."""

from kundli.grahas import GRAHAS, Graha
from kundli.lagna import house_of

# Default spread: one graha per rashi so nothing combines by accident.
_DEFAULT = {"sun": 15.0, "moon": 45.0, "mars": 75.0, "mercury": 105.0, "jupiter": 135.0,
            "venus": 165.0, "saturn": 195.0, "rahu": 225.0, "ketu": 45.0 + 180.0}


class FakeChart:
    def __init__(self, lagna_rashi=0, speeds=None, **positions):
        lons = dict(_DEFAULT)
        lons.update(positions)
        if "rahu" in positions and "ketu" not in positions:
            lons["ketu"] = (positions["rahu"] + 180) % 360
        speeds = speeds or {}
        self.lagna = lagna_rashi * 30 + 10.0
        self.grahas = {k: Graha(k, lons[k] % 360, 0.0, speeds.get(k, 1.0)) for k in GRAHAS}

    @property
    def lagna_rashi(self):
        return int(self.lagna // 30)

    def house(self, key):
        return house_of(self.grahas[key].rashi, self.lagna_rashi)

    def occupants(self, house):
        return [k for k in GRAHAS if self.house(k) == house]


def rashi(index, degree=10.0):
    return index * 30 + degree
