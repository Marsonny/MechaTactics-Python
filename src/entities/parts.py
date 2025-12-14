# src/entities/parts.py

class MechPart:
    """Base class for all mech parts."""
    def __init__(self, name: str, weight: int):
        self.name = name
        self.weight = weight

class Head(MechPart):
    def __init__(self, name, weight, accuracy_mod):
        """accuracy_mod: 1.0 is normal, 1.2 is 20% better, etc."""
        super().__init__(name, weight)
        self.accuracy_mod = accuracy_mod

class Torso(MechPart):
    def __init__(self, name, weight, hp, defense):
        super().__init__(name, weight)
        self.hp = hp
        self.defense = defense

class Arm(MechPart):
    def __init__(self, name, weight, weapon_slots=1):
        super().__init__(name, weight)
        self.weapon_slots = weapon_slots

class Legs(MechPart):
    def __init__(self, name, weight, move_range, max_load, dodge):
        super().__init__(name, weight)
        self.move_range = move_range  # Base squares it can move
        self.max_load = max_load      # Max weight it can carry
        self.dodge = dodge            # Dodge chance

class Core(MechPart):
    def __init__(self, name, weight, max_energy, regen):
        super().__init__(name, weight)
        self.max_energy = max_energy
        self.regen = regen