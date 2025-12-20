class MechPart:
    def __init__(self, name, weight):
        self.name = name
        self.weight = weight

class Head(MechPart):
    def __init__(self, name, weight, accuracy_mod):
        super().__init__(name, weight)
        self.accuracy_mod = accuracy_mod

class Torso(MechPart):
    def __init__(self, name, weight, hp, armor_reduction, armor_chance):
        super().__init__(name, weight)
        self.hp = hp
        # armor_reduction: 0.2 means 20% damage reduction
        self.armor_reduction = armor_reduction 
        # armor_chance: 0.8 means 80% chance to trigger that reduction
        self.armor_chance = armor_chance 

class Arm(MechPart):
    def __init__(self, name, weight, weapon_slots=1):
        super().__init__(name, weight)
        self.weapon_slots = weapon_slots

class Legs(MechPart):
    def __init__(self, name, weight, move_range, max_load, dodge_chance):
        super().__init__(name, weight)
        self.move_range = move_range
        self.max_load = max_load
        self.dodge_chance = dodge_chance # e.g. 0.5 for 50%

class Core(MechPart):
    def __init__(self, name, weight, max_energy, regen):
        super().__init__(name, weight)
        self.max_energy = max_energy
        self.regen = regen