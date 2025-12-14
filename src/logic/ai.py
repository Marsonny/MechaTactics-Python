# src/logic/ai.py
import pygame
from src.logic.pathfinding import get_valid_moves
from src.logic.combat import perform_attack, get_distance, is_in_range

def enemy_turn(game_grid, enemy_mech, player_mech):
    """
    Simple AI:
    1. If out of range, move towards player.
    2. If in range, shoot player.
    """
    if enemy_mech.current_hp <= 0:
        print("Enemy is destroyed and cannot act.")
        return
    
    print(f"--- {enemy_mech.name} Turn ---")
    
    # Regen Energy first
    enemy_mech.regen_energy()
    
    # --- 1. MOVEMENT STEP ---
    # Get all possible moves
    valid_moves = get_valid_moves(game_grid, enemy_mech)
    
    # We want to find the tile that is closest to the player
    best_move = None
    min_dist = get_distance(enemy_mech, player_mech) # Current distance
    
    # Check all reachable tiles
    for (mx, my), cost in valid_moves.items():
        # Calculate distance from this potential spot to the player
        # We assume the mech temporarily is at mx, my for calculation
        dist = abs(mx - player_mech.x) + abs(my - player_mech.y)
        
        # We want to be close, but not ON TOP of the player (dist > 0)
        if dist < min_dist and dist > 0:
            min_dist = dist
            best_move = (mx, my, cost)

    # Execute Move if we found a better spot
    if best_move:
        mx, my, cost = best_move
        print(f"AI Moving to {mx}, {my}")
        enemy_mech.move(mx, my, cost)
    else:
        print("AI decides to stay put.")

    # --- 2. ATTACK STEP ---
    # Check if we have a weapon
    if enemy_mech.weapons:
        weapon = enemy_mech.weapons[0]
        
        # Check if in range and have energy
        if is_in_range(enemy_mech, player_mech, weapon):
            if enemy_mech.current_energy >= weapon.energy_cost:
                print(f"AI Attacking with {weapon.name}!")
                result = perform_attack(enemy_mech, player_mech, weapon)
                print(f"AI Attack Result: {result}")
            else:
                print("AI has low energy, cannot shoot.")
        else:
            print("AI is out of range.")
            
    print("--- AI Turn End ---")