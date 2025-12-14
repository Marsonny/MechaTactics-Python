# src/entities/weapons.py
from enum import Enum

class WeaponType(Enum):
    PHYSICAL = "physical"
    ENERGY = "energy"

class RangeType(Enum):
    SHORT = (2, 4)
    MEDIUM = (5, 8)
    LONG = (9, 15)

class Weapon:
    def __init__(self, name, weight, w_type: WeaponType, r_type: RangeType, damage, energy_cost):
        self.name = name
        self.weight = weight
        self.w_type = w_type
        self.r_type = r_type
        self.damage = damage
        self.energy_cost = energy_cost