# src/entities/mech.py
from src.entities.parts import Head, Torso, Arm, Legs, Core

class Mech:
    def __init__(self, name, head, torso, left_arm, right_arm, legs, core, x=0, y=0):
        self.name = name
        self.head = head
        self.torso = torso
        self.left_arm = left_arm
        self.right_arm = right_arm
        self.legs = legs
        self.core = core
        self.weapons = []

        # POSITION
        self.x = x
        self.y = y
        
        # Dynamic Stats
        self.current_hp = torso.hp
        self.current_energy = core.max_energy

        self.stance = "NORMAL"
        
    def equip_weapon(self, weapon):
        self.weapons.append(weapon)

    def get_total_weight(self):
        w_parts = (self.head.weight + self.torso.weight + 
                   self.left_arm.weight + self.right_arm.weight + 
                   self.legs.weight + self.core.weight)
        w_weapons = sum(w.weight for w in self.weapons)
        return w_parts + w_weapons

    def is_overweight(self):
        return self.get_total_weight() > self.legs.max_load

    def calculate_movement_cost(self, squares_moved):
        weight = self.get_total_weight()
        # Formula: (Distance * Weight) / 50 
        cost = (squares_moved * weight) / 50
        return int(cost)

    def move(self, new_x, new_y, cost):
        self.x = new_x
        self.y = new_y
        self.current_energy -= cost

    # --- ADD THIS MISSING METHOD BELOW ---
    def regen_energy(self):
        # We need to access the regen stat from the core
        self.current_energy += self.core.regen
        # Don't exceed max energy
        if self.current_energy > self.core.max_energy:
            self.current_energy = self.core.max_energy
        self.stance = "NORMAL"
          
    # Add inside Mech class in src/entities/mech.py
    def take_damage(self, amount):
        damage = max(0, amount - self.torso.defense) # Simple defense subtraction
        self.current_hp -= damage
        if self.current_hp < 0:
            self.current_hp = 0
        return damage # Return actual damage taken for UI