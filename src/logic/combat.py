# src/logic/combat.py
import random
from src.entities.weapons import WeaponType

def get_distance(mech1, mech2):
    return abs(mech1.x - mech2.x) + abs(mech1.y - mech2.y)

def is_in_range(attacker, target, weapon):
    dist = get_distance(attacker, target)
    min_r, max_r = weapon.r_type.value
    return min_r <= dist <= max_r

def calculate_hit_chance(attacker, target, weapon):
    """
    Formula: Base (80%) * Head Mod - (Target Dodge * Distance Factor)
    """
    base_acc = 80
    dist = get_distance(attacker, target)
    
    # Head improves accuracy (e.g. 1.2 = +20%)
    accuracy = base_acc * attacker.head.accuracy_mod
    
    # Legs provide dodge
    dodge = target.legs.dodge
    
    # 3. Distance Penalty (New!)
    # Every tile of distance reduces accuracy by 3%
    # This makes the percentage change as you move around.
    dist_penalty = dist * 3
    
    # Distance penalty (Harder to hit things far away with short range weapons, theoretically)
    # For now, we keep it simple:
    final_chance = int(accuracy - dodge - dist_penalty)
    
    # Clamp between 5% and 100%
    return max(5, min(100, final_chance))

def perform_attack(attacker, target, weapon):
    """
    Returns dict: {hit: Bool, damage: Int, log: Str}
    """
    # 1. Pay Energy
    attacker.current_energy -= weapon.energy_cost
    
    # 2. Check Hit Chance (RNG)
    hit_chance = calculate_hit_chance(attacker, target, weapon)
    roll = random.randint(1, 100)
    
    if roll > hit_chance:
        return {"hit": False, "damage": 0, "log": "MISSED!"}
    
    # 3. Calculate Damage
    # Base Damage
    dmg = weapon.damage
    
    # Defense Mitigation
    # Rule: Physical is blocked by Defense. Energy pierces 50% of Defense.
    defense = target.torso.defense
    
    if weapon.w_type == WeaponType.ENERGY:
        effective_defense = defense // 2 # Energy ignores half defense
    else:
        effective_defense = defense # Physical hits full armor
        
    final_damage = max(1, dmg - effective_defense) # Always deal at least 1 dmg on hit
    
    # Apply to Target
    target.take_damage(final_damage)
    
    return {"hit": True, "damage": final_damage, "log": f"HIT! Dealt {final_damage} Dmg"}