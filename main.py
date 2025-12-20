import pygame
import sys
from config import *
from src.logic.grid import Grid
from src.logic.pathfinding import get_valid_moves

from src.entities.parts import Head, Torso, Arm, Legs, Core
from src.entities.mech import Mech
from src.entities.weapons import Weapon, WeaponType, RangeType
from src.logic.combat import perform_attack, calculate_hit_chance, get_distance
from src.logic.ai import enemy_turn

# Define Phases
PHASE_MOVE = "PHASE_MOVE"
PHASE_ATTACK = "PHASE_ATTACK"
PHASE_END_CHOICE = "PHASE_END_CHOICE" # New Phase
PHASE_ENEMY = "PHASE_ENEMY"
PHASE_GAME_OVER = "PHASE_GAME_OVER"

pygame.init()
pygame.font.init()
font = pygame.font.SysFont('Arial', 18)
big_font = pygame.font.SysFont('Arial', 24, bold=True)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Mecha Tactics - Stances & Cover")
clock = pygame.time.Clock()

def create_starter_mech(name, start_x, start_y, is_player):
    if is_player:
        head = Head("Sniper Head", 10, 1.2) # High Acc
        # Torso: 30% armor reduction, 80% chance to block
        torso = Torso("Heavy Hull", 60, hp=150, armor_reduction=0.3, armor_chance=0.8)
        l_arm = Arm("Std Arm", 15)
        r_arm = Arm("Std Arm", 15)
        # Legs: 40% Dodge Chance
        legs = Legs("Tracks", 50, move_range=4, max_load=300, dodge_chance=0.4)
        core = Core("Nuclear Core", 20, max_energy=120, regen=25)
        
        mech = Mech(name, head, torso, l_arm, r_arm, legs, core, start_x, start_y)
        w1 = Weapon("Assault Rifle", 15, WeaponType.PHYSICAL, RangeType.MEDIUM, 30, 15)
        w2 = Weapon("Laser Cannon", 25, WeaponType.ENERGY, RangeType.LONG, 45, 40)
        mech.equip_weapon(w1)
        mech.equip_weapon(w2)
        return mech
    else:
        head = Head("Scout Head", 10, 1.0)
        # Torso: 10% armor reduction, 50% chance
        torso = Torso("Light Hull", 40, hp=80, armor_reduction=0.1, armor_chance=0.5)
        l_arm = Arm("Light Arm", 10)
        r_arm = Arm("Light Arm", 10)
        # Legs: 60% Dodge Chance
        legs = Legs("Hover", 30, move_range=6, max_load=150, dodge_chance=0.6)
        core = Core("Std Core", 20, max_energy=100, regen=15)
        
        mech = Mech(name, head, torso, l_arm, r_arm, legs, core, start_x, start_y)
        w1 = Weapon("SMG", 10, WeaponType.PHYSICAL, RangeType.SHORT, 15, 10)
        mech.equip_weapon(w1)
        return mech

def main():
    game_grid = Grid()
    player_mech = create_starter_mech("Player", 5, 5, True)
    enemy_mech = create_starter_mech("Enemy", 12, 8, False)
    all_mechs = [player_mech, enemy_mech]
    
    camera_x, camera_y = 0, 0
    cam_speed = 10

    current_phase = PHASE_MOVE
    selected_weapon_index = 0
    has_attacked = False 
    last_log = "Welcome Commander. Move Phase."
    
    def refresh_player_moves():
        enemies = [m for m in all_mechs if m != player_mech and m.current_hp > 0]
        return get_valid_moves(game_grid, player_mech, enemies)

    valid_moves = refresh_player_moves()

    # New helper for attack range visualization
    def get_attack_tiles(mech, weapon):
        tiles = []
        min_r, max_r = weapon.r_type.value
        # Scan bounding box around mech
        for y in range(mech.y - max_r, mech.y + max_r + 1):
            for x in range(mech.x - max_r, mech.x + max_r + 1):
                dist = abs(mech.x - x) + abs(mech.y - y)
                if min_r <= dist <= max_r:
                    # Check map bounds
                    if 0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT:
                        tiles.append((x, y))
        return tiles

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                # 'W' - Switch Weapon
                if event.key == pygame.K_w and current_phase == PHASE_ATTACK:
                    selected_weapon_index = (selected_weapon_index + 1) % len(player_mech.weapons)
                    last_log = f"Switched to {player_mech.weapons[selected_weapon_index].name}"

                # STANCE SELECTION (In End Choice Phase)
                if current_phase == PHASE_END_CHOICE:
                    if event.key == pygame.K_1: # DEFEND
                        player_mech.stance = "DEFEND"
                        last_log = "Stance: DEFENDING. Ending Turn..."
                        current_phase = PHASE_ENEMY
                    elif event.key == pygame.K_2: # DODGE
                        player_mech.stance = "DODGE"
                        last_log = "Stance: DODGING. Ending Turn..."
                        current_phase = PHASE_ENEMY
                    
                    # TRIGGER ENEMY TURN IMMEDIATELY AFTER SELECTION
                    if current_phase == PHASE_ENEMY:
                        pygame.display.flip()
                        if enemy_mech.current_hp > 0:
                            # AI Logic
                            enemy_mech.stance = "DEFEND" # Simple AI always defends for now
                            enemy_turn(game_grid, enemy_mech, player_mech)
                            
                            current_phase = PHASE_MOVE
                            player_mech.regen_energy()
                            has_attacked = False
                            valid_moves = refresh_player_moves()
                        else:
                            current_phase = PHASE_GAME_OVER

                # SPACE - Next Phase
                elif event.key == pygame.K_SPACE:
                    if current_phase == PHASE_MOVE:
                        current_phase = PHASE_ATTACK
                        valid_moves = {}
                        last_log = "Attack Phase. Select Target."
                        
                    elif current_phase == PHASE_ATTACK:
                        current_phase = PHASE_END_CHOICE
                        last_log = "End Phase: Press [1] to DEFEND or [2] to DODGE."

            # MOUSE INPUT
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: 
                    mx, my = pygame.mouse.get_pos()
                    if my > UI_HEIGHT:
                        grid_x = (mx + camera_x) // TILE_SIZE
                        grid_y = (my - UI_HEIGHT + camera_y) // TILE_SIZE

                        if current_phase == PHASE_MOVE:
                            if (grid_x, grid_y) in valid_moves:
                                cost = valid_moves[(grid_x, grid_y)]
                                player_mech.move(grid_x, grid_y, cost)
                                valid_moves = refresh_player_moves()
                        
                        elif current_phase == PHASE_ATTACK:
                            if enemy_mech.x == grid_x and enemy_mech.y == grid_y:
                                if enemy_mech.current_hp <= 0:
                                    last_log = "Target destroyed!"
                                elif has_attacked:
                                    last_log = "Weapons Overheated!"
                                else:
                                    weapon = player_mech.weapons[selected_weapon_index]
                                    if player_mech.current_energy < weapon.energy_cost:
                                        last_log = "Low Energy!"
                                    else:
                                        # PASS GRID TO COMBAT
                                        result = perform_attack(player_mech, enemy_mech, weapon, game_grid)
                                        last_log = result["log"]
                                        has_attacked = True

        # --- DRAWING ---
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]: camera_x -= cam_speed
        if keys[pygame.K_RIGHT]: camera_x += cam_speed
        if keys[pygame.K_UP]: camera_y -= cam_speed
        if keys[pygame.K_DOWN]: camera_y += cam_speed
        
        camera_x = max(0, min(camera_x, (GRID_WIDTH * TILE_SIZE) - SCREEN_WIDTH))
        camera_y = max(0, min(camera_y, (GRID_HEIGHT * TILE_SIZE) - (SCREEN_HEIGHT - UI_HEIGHT)))

        screen.fill(BLACK)

        # WORLD
        world_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT - UI_HEIGHT))
        world_surface.fill(BLACK)

        # Pre-calc attack tiles if in attack phase
        attack_tiles = []
        if current_phase == PHASE_ATTACK:
            attack_tiles = get_attack_tiles(player_mech, player_mech.weapons[selected_weapon_index])

        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                rect_x = (x * TILE_SIZE) - camera_x
                rect_y = (y * TILE_SIZE) - camera_y

                if -TILE_SIZE < rect_x < SCREEN_WIDTH and -TILE_SIZE < rect_y < SCREEN_HEIGHT:
                    color = GREEN
                    if game_grid.map_data[y][x] == 1: color = DARK_GRAY
                    
                    # Highlight Move
                    if current_phase == PHASE_MOVE and (x, y) in valid_moves: 
                        color = (0, 0, 150)
                    
                    # Highlight Attack Range (Red Overlay)
                    if current_phase == PHASE_ATTACK and (x, y) in attack_tiles:
                        # Blend red
                        if color == GREEN: color = (100, 50, 0)
                        elif color == DARK_GRAY: color = (100, 100, 100)
                    
                    pygame.draw.rect(world_surface, color, (rect_x, rect_y, TILE_SIZE, TILE_SIZE))
                    pygame.draw.rect(world_surface, GRAY, (rect_x, rect_y, TILE_SIZE, TILE_SIZE), 1)

        # Mechs
        for m in all_mechs:
            px = (m.x * TILE_SIZE) - camera_x
            py = (m.y * TILE_SIZE) - camera_y
            color = (50, 50, 50) if m.current_hp <= 0 else (RED if m == player_mech else (200, 0, 200))
            if -TILE_SIZE < px < SCREEN_WIDTH and -TILE_SIZE < py < SCREEN_HEIGHT:
                pygame.draw.rect(world_surface, color, (px + 5, py + 5, TILE_SIZE - 10, TILE_SIZE - 10))

        screen.blit(world_surface, (0, UI_HEIGHT))

        # UI HEADER
        pygame.draw.rect(screen, (30, 30, 40), (0, 0, SCREEN_WIDTH, UI_HEIGHT))
        pygame.draw.line(screen, WHITE, (0, UI_HEIGHT), (SCREEN_WIDTH, UI_HEIGHT), 2)
        
        # Player Stats
        pygame.draw.rect(screen, (50, 50, 60), (10, 10, 200, 80))
        hp_txt = big_font.render(f"HP: {player_mech.current_hp}/{player_mech.torso.hp}", True, (255, 100, 100))
        en_txt = big_font.render(f"EN: {player_mech.current_energy}", True, (100, 200, 255))
        # Show Current Stance
        stance_txt = font.render(f"Stance: {player_mech.stance}", True, (255, 255, 0))
        
        screen.blit(hp_txt, (20, 15))
        screen.blit(en_txt, (20, 40))
        screen.blit(stance_txt, (20, 65))

        # Center Info
        if current_phase == PHASE_MOVE:
            phase_lbl = big_font.render("MOVE PHASE", True, (0, 255, 0))
        elif current_phase == PHASE_ATTACK:
            phase_lbl = big_font.render("ATTACK PHASE", True, (255, 50, 50))
        elif current_phase == PHASE_END_CHOICE:
            phase_lbl = big_font.render("CHOOSE STANCE", True, (0, 255, 255))
        elif current_phase == PHASE_GAME_OVER:
            phase_lbl = big_font.render("GAME OVER", True, (255, 255, 0))
        else:
            phase_lbl = big_font.render("ENEMY TURN", True, (200, 0, 200))
        
        screen.blit(phase_lbl, (250, 15))
        screen.blit(font.render(last_log, True, (255, 255, 200)), (250, 55))

        # Weapon/Enemy Info
        pygame.draw.rect(screen, (50, 50, 60), (500, 10, 280, 80))
        curr_wep = player_mech.weapons[selected_weapon_index]
        screen.blit(font.render(f"[{curr_wep.name}]", True, WHITE), (510, 15))
        
        if current_phase == PHASE_ATTACK and not has_attacked:
            # Pass GRID to calc hit chance
            hit_prob = calculate_hit_chance(player_mech, enemy_mech, curr_wep, game_grid)
            screen.blit(font.render(f"Hit Chance: {hit_prob}%", True, (100, 255, 100)), (510, 35))
        
        screen.blit(font.render(f"Enemy HP: {enemy_mech.current_hp}", True, (255, 150, 255)), (650, 60))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()