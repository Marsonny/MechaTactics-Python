import pygame
import sys
from config import *
from src.logic.grid import Grid
from src.logic.pathfinding import get_valid_moves

from src.entities.parts import Head, Torso, Arm, Legs, Core
from src.entities.mech import Mech
from src.entities.weapons import Weapon, WeaponType, RangeType
from src.logic.combat import perform_attack, calculate_hit_chance
from src.logic.ai import enemy_turn

# Define Phases
PHASE_MOVE = "PHASE_MOVE"
PHASE_ATTACK = "PHASE_ATTACK"
PHASE_ENEMY = "PHASE_ENEMY"
PHASE_GAME_OVER = "PHASE_GAME_OVER" # Added Game Over state

pygame.init()
pygame.font.init()
font = pygame.font.SysFont('Arial', 18)
big_font = pygame.font.SysFont('Arial', 30, bold=True)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Mecha Tactics - Refined Combat")
clock = pygame.time.Clock()

def create_starter_mech(name, start_x, start_y, is_player):
    if is_player:
        head = Head("Sniper Head", 10, 1.2) 
        torso = Torso("Heavy Hull", 60, 120, 8)
        l_arm = Arm("Std Arm", 15)
        r_arm = Arm("Std Arm", 15)
        legs = Legs("Tracks", 50, move_range=4, max_load=300, dodge=5)
        core = Core("Nuclear Core", 20, max_energy=120, regen=25)
        mech = Mech(name, head, torso, l_arm, r_arm, legs, core, start_x, start_y)
        
        w1 = Weapon("Assault Rifle", 15, WeaponType.PHYSICAL, RangeType.MEDIUM, 30, 15)
        w2 = Weapon("Laser Cannon", 25, WeaponType.ENERGY, RangeType.LONG, 45, 40)
        mech.equip_weapon(w1)
        mech.equip_weapon(w2)
        return mech
    else:
        head = Head("Scout Head", 10, 1.0)
        torso = Torso("Light Hull", 40, 80, 2)
        l_arm = Arm("Light Arm", 10)
        r_arm = Arm("Light Arm", 10)
        legs = Legs("Hover", 30, move_range=6, max_load=150, dodge=20)
        core = Core("Std Core", 20, max_energy=100, regen=15)
        mech = Mech(name, head, torso, l_arm, r_arm, legs, core, start_x, start_y)
        w1 = Weapon("SMG", 10, WeaponType.PHYSICAL, RangeType.SHORT, 15, 10)
        mech.equip_weapon(w1)
        return mech

def main():
    game_grid = Grid()
    player_mech = create_starter_mech("Player", 5, 5, True)
    enemy_mech = create_starter_mech("Enemy", 10, 5, False)
    all_mechs = [player_mech, enemy_mech]
    
    camera_x, camera_y = 0, 0
    cam_speed = 10

    current_phase = PHASE_MOVE
    selected_weapon_index = 0
    has_attacked = False 
    last_log = "Welcome Commander. Move Phase."
    
    # Valid Moves Helper
    def refresh_player_moves():
        enemies = [m for m in all_mechs if m != player_mech and m.current_hp > 0]
        return get_valid_moves(game_grid, player_mech, enemies)

    selected_mech = None
    valid_moves = refresh_player_moves()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            # --- KEYBOARD ---
            if event.type == pygame.KEYDOWN:
                
                # 'W' - Switch Weapon (RESTRICTED TO ATTACK PHASE)
                if event.key == pygame.K_w:
                    if current_phase == PHASE_ATTACK:
                        selected_weapon_index = (selected_weapon_index + 1) % len(player_mech.weapons)
                        last_log = f"Switched to {player_mech.weapons[selected_weapon_index].name}"
                    else:
                        last_log = "Can only switch weapons in Attack Phase!"

                # SPACE - End Phase
                if event.key == pygame.K_SPACE:
                    if current_phase == PHASE_MOVE:
                        current_phase = PHASE_ATTACK
                        valid_moves = {}
                        last_log = "Attack Phase. Select Target. Press 'W' to Switch."
                        
                    elif current_phase == PHASE_ATTACK:
                        current_phase = PHASE_ENEMY
                        last_log = "Enemy Turn..."
                        
                        # Check Win Condition
                        if enemy_mech.current_hp <= 0:
                            last_log = "VICTORY! Enemy destroyed."
                            current_phase = PHASE_GAME_OVER
                        else:
                            # Run AI
                            enemy_turn(game_grid, enemy_mech, player_mech)
                            
                            # Back to Player
                            current_phase = PHASE_MOVE
                            player_mech.regen_energy()
                            has_attacked = False
                            valid_moves = refresh_player_moves()
                            last_log = "Your Turn. Move Phase."

            # --- MOUSE ---
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: 
                    mx, my = pygame.mouse.get_pos()
                    grid_x = (mx + camera_x) // TILE_SIZE
                    grid_y = (my + camera_y) // TILE_SIZE

                    if current_phase == PHASE_MOVE:
                        if (grid_x, grid_y) in valid_moves:
                            cost = valid_moves[(grid_x, grid_y)]
                            player_mech.move(grid_x, grid_y, cost)
                            valid_moves = refresh_player_moves()
                    
                    elif current_phase == PHASE_ATTACK:
                        if enemy_mech.x == grid_x and enemy_mech.y == grid_y:
                            if enemy_mech.current_hp <= 0:
                                last_log = "Target is already destroyed!"
                            elif has_attacked:
                                last_log = "Already attacked this turn!"
                            else:
                                weapon = player_mech.weapons[selected_weapon_index]
                                if player_mech.current_energy < weapon.energy_cost:
                                    last_log = "Not Enough Energy!"
                                else:
                                    # Perform Attack
                                    result = perform_attack(player_mech, enemy_mech, weapon)
                                    last_log = result["log"]
                                    
                                    # MARK AS ATTACKED (Hit or Miss)
                                    has_attacked = True

        # --- DRAWING ---
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]: camera_x -= cam_speed
        if keys[pygame.K_RIGHT]: camera_x += cam_speed
        if keys[pygame.K_UP]: camera_y -= cam_speed
        if keys[pygame.K_DOWN]: camera_y += cam_speed
        
        camera_x = max(0, min(camera_x, (GRID_WIDTH * TILE_SIZE) - SCREEN_WIDTH))
        camera_y = max(0, min(camera_y, (GRID_HEIGHT * TILE_SIZE) - SCREEN_HEIGHT))

        screen.fill(BLACK)

        # Grid
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                rect_x = (x * TILE_SIZE) - camera_x
                rect_y = (y * TILE_SIZE) - camera_y
                if -TILE_SIZE < rect_x < SCREEN_WIDTH and -TILE_SIZE < rect_y < SCREEN_HEIGHT:
                    color = GREEN
                    if game_grid.map_data[y][x] == 1: color = DARK_GRAY
                    if current_phase == PHASE_MOVE and (x, y) in valid_moves: color = (0, 0, 150)
                    pygame.draw.rect(screen, color, (rect_x, rect_y, TILE_SIZE, TILE_SIZE))
                    pygame.draw.rect(screen, GRAY, (rect_x, rect_y, TILE_SIZE, TILE_SIZE), 1)

        # Mechs
        for m in all_mechs:
            px = (m.x * TILE_SIZE) - camera_x
            py = (m.y * TILE_SIZE) - camera_y
            color = (50, 50, 50) if m.current_hp <= 0 else (RED if m == player_mech else (200, 0, 200))
            if -TILE_SIZE < px < SCREEN_WIDTH and -TILE_SIZE < py < SCREEN_HEIGHT:
                pygame.draw.rect(screen, color, (px + 5, py + 5, TILE_SIZE - 10, TILE_SIZE - 10))

        # UI
        pygame.draw.rect(screen, (20, 20, 30), (0, 0, SCREEN_WIDTH, 100))
        pygame.draw.line(screen, WHITE, (0, 100), (SCREEN_WIDTH, 100), 2)
        
        hp_txt = font.render(f"HP: {player_mech.current_hp}", True, WHITE)
        en_txt = font.render(f"EN: {player_mech.current_energy}", True, (100, 255, 255))
        screen.blit(hp_txt, (20, 10))
        screen.blit(en_txt, (20, 35))

        if current_phase == PHASE_MOVE:
            phase_lbl = big_font.render("MOVE PHASE", True, (0, 255, 0))
        elif current_phase == PHASE_ATTACK:
            phase_lbl = big_font.render("ATTACK PHASE", True, (255, 50, 50))
        elif current_phase == PHASE_GAME_OVER:
            phase_lbl = big_font.render("GAME OVER", True, (255, 255, 0))
        else:
            phase_lbl = big_font.render("ENEMY TURN", True, (200, 0, 200))
        
        screen.blit(phase_lbl, (300, 10))
        screen.blit(font.render(last_log, True, (255, 255, 0)), (300, 50))

        # Weapon Info
        curr_wep = player_mech.weapons[selected_weapon_index]
        screen.blit(font.render(f"Weap: {curr_wep.name}", True, WHITE), (550, 10))
        
        # Live Hit Chance Preview
        if current_phase == PHASE_ATTACK and not has_attacked:
            hit_prob = calculate_hit_chance(player_mech, enemy_mech, curr_wep)
            screen.blit(font.render(f"Hit Chance: {hit_prob}%", True, (100, 255, 100)), (550, 30))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()