import random
from src.entities.weapons import WeaponType

def get_distance(mech1, mech2):
    return abs(mech1.x - mech2.x) + abs(mech1.y - mech2.y)

def has_line_of_sight(grid, x1, y1, x2, y2):
    """
    Checks if there are obstacles between two points.
    Returns: (has_sight, cover_penalty)
    """
    # Simple algorithm: Check tiles along the path
    # This is a basic approximation for grid movement
    min_x, max_x = min(x1, x2), max(x1, x2)
    min_y, max_y = min(y1, y2), max(y1, y2)
    
    obstacle_count = 0
    
    # We scan the bounding box between units (simplified LoS)
    # A true raycast is better but this works for grids
    dist = abs(x1 - x2) + abs(y1 - y2)
    steps = int(dist)
    
    if steps == 0: return True, 0

    # Bresenham-like Line check
    current_x, current_y = x1, y1
    dx = x2 - x1
    dy = y2 - y1
    
    for i in range(1, steps): # Skip start and end
        t = i / steps
        check_x = int(x1 + dx * t)
        check_y = int(y1 + dy * t)
        
        if grid.map_data[check_y][check_x] == 1:
            obstacle_count += 1
            
    # Cover Penalty: 15% per obstacle passed through
    penalty = obstacle_count * 15
    return obstacle_count == 0, penalty

def calculate_hit_chance(attacker, target, weapon, grid):
    """
    1. Base = 100%
    2. Range Check (If out of range -> 0%)
    3. Subtract Obstacle Penalty
    4. Subtract Distance Penalty
    """
    dist = get_distance(attacker, target)
    min_r, max_r = weapon.r_type.value
    
    # 1. RANGE CHECK
    if dist < min_r or dist > max_r:
        return 0 # Invalid
    
    base_acc = 100
    
    # 2. COVER CHECK
    _, cover_penalty = has_line_of_sight(grid, attacker.x, attacker.y, target.x, target.y)
    
    # 3. DISTANCE FACTOR (Farther = Harder)
    # But Accuracy Mod from Head helps here
    # Formula: Penalty = (Distance * 5) / Head_Accuracy_Mod
    dist_penalty = (dist * 5) / attacker.head.accuracy_mod
    
    final_chance = base_acc - cover_penalty - dist_penalty
    
    return int(max(0, min(100, final_chance)))

def perform_attack(attacker, target, weapon, grid):
    # 1. Pay Energy
    attacker.current_energy -= weapon.energy_cost
    
    # 2. Check Hit
    hit_chance = calculate_hit_chance(attacker, target, weapon, grid)
    
    log_msg = ""
    
    # ROLL FOR HIT
    roll = random.randint(1, 100)
    
    if roll > hit_chance:
        return {"hit": False, "damage": 0, "log": "MISSED (Accuracy)"}
    
    # --- HIT CONFIRMED: RESOLVE DAMAGE vs STANCE ---
    
    damage = weapon.damage
    final_damage = damage
    log_details = ""
    
    # CASE A: TARGET IS DODGING
    if target.stance == "DODGE":
        dodge_roll = random.random() # 0.0 to 1.0
        if dodge_roll <= target.legs.dodge_chance:
            # SUCCESSFUL DODGE
            return {"hit": True, "damage": 0, "log": "ATTACK DODGED COMPLETELY!"}
        else:
            # FAILED DODGE -> RAW DAMAGE (Ignore Armor)
            final_damage = damage
            log_details = "(Dodge Failed! Full Damage)"

    # CASE B: TARGET IS DEFENDING
    elif target.stance == "DEFEND":
        block_roll = random.random()
        if block_roll <= target.torso.armor_chance:
            # SUCCESSFUL BLOCK
            reduction = int(damage * target.torso.armor_reduction)
            final_damage = max(1, damage - reduction)
            log_details = f"(Blocked! -{reduction} Dmg)"
        else:
            # FAILED BLOCK -> Normal Damage
            log_details = "(Block Failed)"
            
    # CASE C: NORMAL (No stance bonus)
    else:
        # Standard mitigation could go here if you want passive armor
        pass

    # APPLY DAMAGE
    target.take_damage(final_damage)
    
    return {"hit": True, "damage": final_damage, "log": f"HIT! {final_damage} Dmg {log_details}"}