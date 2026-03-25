import pygame
import sys
from src.ui import Button, Tooltip
from src.game import GameManager, GameState
from src.map import Map
from src.hero import Hero
from src.index import skillIndex

FPS = 60
BG_COLOR = (20, 20, 20)
TEXT_COLOR = (255, 255, 255)

def wrap_text(text, font, max_width):
    words = text.split(' ')
    lines = []
    current_line = []
    for word in words:
        test_line = ' '.join(current_line + [word])
        if font.size(test_line)[0] <= max_width:
            current_line.append(word)
        else:
            lines.append(' '.join(current_line))
            current_line = [word]
    lines.append(' '.join(current_line))
    return lines

def main():
    pygame.init()
    info = pygame.display.Info()
    WIDTH, HEIGHT = info.current_w, info.current_h
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
    pygame.display.set_caption("SpellSpark")
    clock = pygame.time.Clock()

    font_large = pygame.font.SysFont("consolas", 32, bold=True)
    font_med = pygame.font.SysFont("consolas", 24)
    font_small = pygame.font.SysFont("consolas", 18)
    tooltip = Tooltip(font_small)

    # Initialize Game
    myMap = Map()
    myMap.createMap()
    hero = Hero(100, 100, [], {}, "Clancy", "Mage")
    hero.name = "Klanxi"
    manager = GameManager(myMap.getMap(), hero)
    manager.advance_chamber() # Start the first encounter

    # Level up state variables
    selected_skill = None
    
    running = True
    while running:
        # Dynamic Buttons Construction
        buttons = []
        
        # We define a "Next/Continue" button for states that just need an acknowledgement
        continue_btn = Button(WIDTH//2 - 100, 400, 200, 50, "Continue", font_med)
        
        if manager.state == GameState.PLAYER_TURN:
            COLS = 4
            BTN_W, BTN_H, BTN_PAD = 220, 55, 12
            skills = manager.hero.getSkills()
            rows_needed = (len(skills) + COLS - 1) // COLS
            grid_h = rows_needed * BTN_H + (rows_needed - 1) * BTN_PAD
            grid_start_y = HEIGHT - grid_h - 30

            for i, skill_no in enumerate(skills):
                col = i % COLS
                row = i // COLS
                # Centre each row independently (last row may have fewer buttons)
                num_in_row = min(COLS, len(skills) - row * COLS)
                row_width = num_in_row * BTN_W + (num_in_row - 1) * BTN_PAD
                bx = (WIDTH - row_width) // 2 + col * (BTN_W + BTN_PAD)
                by = grid_start_y + row * (BTN_H + BTN_PAD)
                name = skillIndex[skill_no][0]
                mp_cost = skillIndex[skill_no][1]
                dmg = skillIndex[skill_no][2]
                tt = f"Mana Cost: {mp_cost}\nDMG: {dmg}"
                btn = Button(bx, by, BTN_W, BTN_H, name, font_med, tooltip_text=tt)
                btn.action = ('skill', skill_no)

                # Disable if not enough mana
                if manager.hero.mp < mp_cost:
                    btn.disabled = True
                    btn.color = (50, 20, 20)

                buttons.append(btn)
                
        elif manager.state == GameState.LEVEL_UP_SKILLS:
            start_y = 250
            unlearned = [k for k in skillIndex.keys() if k not in manager.hero.getSkills()]
            
            # Unlearned skill buttons
            for i, skill_no in enumerate(unlearned):
                bx = WIDTH//2 - 300 + (len(buttons) % 2 * 320)
                by = start_y + (len(buttons) // 2 * 60)
                name = skillIndex[skill_no][0]
                tt = f"Mana Cost: {skillIndex[skill_no][1]}\nDMG: {skillIndex[skill_no][2]}"
                
                # Highlight if selected
                color = (40, 100, 40) if selected_skill == skill_no else (70, 70, 70)
                
                btn = Button(bx, by, 280, 50, name, font_med, tooltip_text=tt, color=color)
                btn.action = ('select_skill', skill_no)
                buttons.append(btn)

            # Confirm button
            confirm_btn = Button(WIDTH//2 - 150, HEIGHT - 120, 300, 50, "Confirm Selection", font_med, color=(100, 40, 40))
            if selected_skill is None:
                confirm_btn.disabled = True
            else:
                confirm_btn.action = ('confirm_skill', selected_skill)
            buttons.append(confirm_btn)
            
        elif manager.state in [GameState.ENCOUNTER_INFO, GameState.ENEMY_TURN, GameState.REST, GameState.LOOT]:
            continue_btn.action = ('continue', None)
            buttons.append(continue_btn)
            
        elif manager.state in [GameState.GAME_OVER, GameState.VICTORY]:
            continue_btn.text = "Exit Game"
            continue_btn.action = ('exit', None)
            buttons.append(continue_btn)

        # Event Handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            for btn in buttons:
                if btn.handle_event(event):
                    if btn.action:
                        action_type, val = btn.action
                        if action_type == 'skill':
                            manager.player_attack(val)
                        elif action_type == 'continue':
                            if manager.state == GameState.ENCOUNTER_INFO:
                                manager.state = GameState.PLAYER_TURN
                            elif manager.state == GameState.ENEMY_TURN:
                                manager.enemy_attack()
                            elif manager.state == GameState.REST:
                                manager.heal_rest()
                            elif manager.state == GameState.LOOT:
                                # For simplicity, auto-loot first item or handle properly later
                                if hasattr(manager.current_encounter, 'loot') and manager.current_encounter.loot:
                                    manager.loot_item(0)
                                else:
                                    manager.advance_chamber()
                        elif action_type == 'select_skill':
                            selected_skill = val
                        elif action_type == 'confirm_skill':
                            manager.learn_skill(val)
                            selected_skill = None
                        elif action_type == 'exit':
                            running = False

        # Rendering
        screen.fill(BG_COLOR)

        # Hero Stats (Top Left)
        hero_txt = font_med.render(f"Hero: {hero.name} | HP: {hero.hp}/{hero.maxHp} | MP: {hero.mp}/{hero.maxMp}", True, (50, 200, 50))
        screen.blit(hero_txt, (20, 20))

        # Enemy Info (Top Center)
        if manager.current_encounter and hasattr(manager.current_encounter, 'hp'):
            enemy_txt = font_large.render(f"Enemy ({manager.current_encounter.getType()}) HP: {manager.current_encounter.hp}", True, (255, 50, 50))
            screen.blit(enemy_txt, (WIDTH//2 - enemy_txt.get_width()//2, 80))
        elif manager.state == GameState.REST:
            rest_txt = font_large.render("Rest Chamber", True, (50, 255, 255))
            screen.blit(rest_txt, (WIDTH//2 - rest_txt.get_width()//2, 80))

        # Combat Log (Middle)
        if manager.combat_log:
            last_action_txt = font_med.render(f"Last Action: {manager.combat_log[0]}", True, TEXT_COLOR)
            screen.blit(last_action_txt, (WIDTH//2 - last_action_txt.get_width()//2, 140))

        # Draw Buttons
        active_tooltip = None
        for btn in buttons:
            btn.draw(screen)
            if btn.is_hovered and not btn.disabled and btn.tooltip_text:
                active_tooltip = btn.tooltip_text

        # Draw tooltip last so it's on top
        if active_tooltip:
            tooltip.draw(screen, active_tooltip, pygame.mouse.get_pos())

        # General Log (Bottom)
        log_y = HEIGHT - 30
        for log_msg in manager.general_log[:2]: # Show last 2 general messages
            log_txt = font_small.render(f"> {log_msg}", True, (150, 150, 150))
            screen.blit(log_txt, (20, log_y))
            log_y -= 25

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
