import unittest
import sys
import os

# Add the main folder to python path so we can import src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.entities.parts import Head, Torso, Arm, Legs, Core
from src.entities.mech import Mech
from src.entities.weapons import Weapon, WeaponType, RangeType

class TestMechStats(unittest.TestCase):
    
    def setUp(self):
        """This runs before every test. We build a standard mech here."""
        self.head = Head("Sniper Head", weight=10, accuracy_mod=1.2)
        self.torso = Torso("Iron Torso", weight=50, hp=100, defense=10)
        self.l_arm = Arm("Basic Arm", weight=10)
        self.r_arm = Arm("Basic Arm", weight=10)
        self.legs = Legs("Tank Legs", weight=40, move_range=4, max_load=200, dodge=5)
        self.core = Core("Nuclear Core", weight=20, max_energy=100, regen=10)
        
        self.mech = Mech("TestBot", self.head, self.torso, self.l_arm, self.r_arm, self.legs, self.core)

    def test_total_weight(self):
        # 10+50+10+10+40+20 = 140
        self.assertEqual(self.mech.get_total_weight(), 140)

    def test_overweight_logic(self):
        # Current weight 140, Max Load 200. Should be False.
        self.assertFalse(self.mech.is_overweight())
        
        # Add a super heavy weapon
        heavy_gun = Weapon("Big Gun", 100, WeaponType.PHYSICAL, RangeType.LONG, 50, 10)
        self.mech.equip_weapon(heavy_gun)
        
        # New weight 240. Should be True.
        self.assertTrue(self.mech.is_overweight())

    def test_energy_regen(self):
        self.mech.current_energy = 50
        self.mech.regen_energy()
        # 50 + 10 regen = 60
        self.assertEqual(self.mech.current_energy, 60)

if __name__ == '__main__':
    unittest.main()