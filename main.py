import pygame
import pygame.freetype
import sys
import math
from src.ui import Button, Tooltip
from src.game import GameManager, GameState
from src.map import Map
from src.hero import Hero
from src.index import skillIndex, itemIndex
from src.sprites import SpriteAnimator, BattleAnimator, AnimState

FPS = 60
BG_COLOR = (20, 20, 20)
TEXT_COLOR = (255, 255, 255)
BACKGROUND_PATH = "assets/sprites/battleback1.png"

# ---------------------------------------------------------------------------
# Sprite sheet configuration
# ---------------------------------------------------------------------------

ADV_SHEET   = "assets/sprites/Adventurer Sprite Sheet v1.6.png"
GHOUL_SHEET = "assets/sprites/Ghoul Sprite Sheet.png"

# Adventurer: 32x32 frames, 13 cols x 16 rows
# flip=False — sheet already faces RIGHT, hero attacks rightward
# scale=4    → 128x128 display size
ADV_ANIMS = {
    AnimState.IDLE:   (0,  13, 10),   # row 0, 13 frames, 10 fps
    AnimState.RUN:    (1,   8, 14),   # row 1,  8 frames, 14 fps
    AnimState.ATTACK: (2,  10, 20),   # row 2, 10 frames, 20 fps
    AnimState.HURT:   (5,   6, 18),   # row 5,  6 frames, 18 fps
    AnimState.DIE:    (6,   4,  8),   # row 6,  4 frames,  8 fps
}

# Ghoul: 32x32 frames, 8 cols x 5 rows  (frame_w halved — 64 was capturing 2 sprites)
# flip=True  so enemy faces LEFT  (sheet default is right-facing)
# scale=4    → 128x128 display size, matching hero
GHOUL_ANIMS = {
    AnimState.IDLE:   (0, 4,  8),    # row 0, 4 frames,  8 fps — standing idle
    AnimState.RUN:    (1, 8, 12),    # row 1, 8 frames, 12 fps — walk cycle
    AnimState.ATTACK: (2, 6, 14),    # row 2, 6 frames, 14 fps — claw swing
    AnimState.HURT:   (3, 4, 14),    # row 3, 4 frames, 14 fps — recoil
    AnimState.DIE:    (4, 6,  8),    # row 4, 6 frames,  8 fps — death
}


def make_hero_animator():
    """Create a fresh Adventurer SpriteAnimator."""
    return SpriteAnimator(
        ADV_SHEET, frame_w=32, frame_h=32,
        animations=ADV_ANIMS,
        flip=False,   # sheet already faces right — hero attacks rightward
        scale=4,
    )


def make_enemy_animator():
    """Create a fresh Ghoul SpriteAnimator (used for Goblin and Skeleton)."""
    return SpriteAnimator(
        GHOUL_SHEET, frame_w=32, frame_h=32,
        animations=GHOUL_ANIMS,
        flip=True,    # flip to face left — enemy attacks leftward toward hero
        scale=4,
    )

def wrap_text(text, font, size, max_width):
    words = text.split(' ')
    lines = []
    current_line = []
    for word in words:
        test_line = ' '.join(current_line + [word])
        w, _ = font.get_rect(test_line, size=size).size
        if w <= max_width:
            current_line.append(word)
        else:
            lines.append(' '.join(current_line))
            current_line = [word]
    lines.append(' '.join(current_line))
    return lines

def ft_render(font, text, size, color, surface, pos, center=False):
    """Render freetype text. Returns the blit rect."""
    surf, rect = font.render(text, fgcolor=color, size=size)
    if center:
        rect.center = pos
    else:
        rect.topleft = pos
    surface.blit(surf, rect)
    return rect

def main():
    pygame.init()
    info = pygame.display.Info()
    WIDTH, HEIGHT = info.current_w, info.current_h
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
    pygame.display.set_caption("SpellSpark")
    clock = pygame.time.Clock()

    # Load and scale background
    try:
        bg_raw = pygame.image.load(BACKGROUND_PATH).convert()
        bg_image = pygame.transform.smoothscale(bg_raw, (WIDTH, HEIGHT))
    except Exception:
        bg_image = None

    # ── Battle positions ────────────────────────────────────────────────
    # Characters sit in the upper-middle area of the screen, above the buttons.
    # BATTLE_Y is roughly 42% down the screen.
    BATTLE_Y      = int(HEIGHT * 0.42)
    HERO_HOME_X   = int(WIDTH  * 0.20)   # hero rests far left
    ENEMY_HOME_X  = int(WIDTH  * 0.78)   # enemy rests far right
    SPRITE_HALF   = 64                   # half of 128px display width
    # Targets: hero 40px overlap, enemy 45px overlap
    HERO_TGT_X    = ENEMY_HOME_X - SPRITE_HALF - SPRITE_HALF + 40
    ENEMY_TGT_X   = HERO_HOME_X  + SPRITE_HALF + SPRITE_HALF - 45

    # ── Sprite animators ────────────────────────────────────────────────
    hero_anim  = make_hero_animator()
    enemy_anim = make_enemy_animator()

    battle_anim = BattleAnimator(
        hero_anim,  enemy_anim,
        hero_home   = (HERO_HOME_X,  BATTLE_Y),
        enemy_home  = (ENEMY_HOME_X, BATTLE_Y),
        hero_target = (HERO_TGT_X,   BATTLE_Y),
        enemy_target= (ENEMY_TGT_X,  BATTLE_Y),
    )

    # Semi-transparent overlay to keep UI readable over the background
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 140))

    # freetype fonts — crisp anti-aliased rendering at any size
    pygame.freetype.init()
    try:
        ft = pygame.freetype.SysFont("Consolas", 1)  # size set per-render
    except Exception:
        ft = pygame.freetype.SysFont(None, 1)         # fallback to default
    ft.antialiased = True
    ft.strong      = False

    SZ_LARGE = 30
    SZ_MED   = 22
    SZ_SMALL = 16

    # Title screen font — bold and dramatic
    try:
        title_ft = pygame.freetype.SysFont("Impact", 1)
    except Exception:
        try:
            title_ft = pygame.freetype.SysFont("Arial Black", 1)
        except Exception:
            title_ft = ft
    title_ft.antialiased = True
    SZ_TITLE = 110

    # Keep legacy aliases so button font refs still work (Button uses _render_text helper)
    font_large = ft
    font_med   = ft
    font_small = ft
    tooltip = Tooltip(ft, size=SZ_SMALL)

    # Initialize Game
    myMap = Map()
    myMap.createMap()
    hero = Hero(100, 100, [], {}, "Clancy", "Mage")
    hero.name = "Klanxi"
    manager = GameManager(myMap.getMap(), hero)
    # Game starts on title screen; advance_chamber() is called when "Start" is clicked

    # UI state variables
    selected_skill = None
    show_inventory = False
    paused         = False

    running = True
    last_ticks = pygame.time.get_ticks()
    while running:
        # ── Delta time ───────────────────────────────────────────────────────
        now       = pygame.time.get_ticks()
        dt_ms     = now - last_ticks
        last_ticks = now

        # ── Update battle animations (frozen while paused) ───────────────────────
        if not paused:
            battle_anim.update(dt_ms)

        # Auto-trigger enemy die animation once battle sequence finishes
        if manager.state == GameState.ENEMY_FELLED and not battle_anim.animating:
            if battle_anim.enemy._state != AnimState.DIE:
                battle_anim.enemy.set_state(AnimState.DIE)

        # Auto-trigger hero die animation on game over
        if manager.state == GameState.GAME_OVER and not battle_anim.animating:
            if battle_anim.hero._state != AnimState.DIE:
                battle_anim.hero.set_state(AnimState.DIE)

        # Dynamic Buttons Construction
        buttons = []
        
        # We define a "Next/Continue" button for states that just need an acknowledgement
        continue_btn = Button(WIDTH//2 - 100, 400, 200, 50, "Continue", font_med, font_size=SZ_MED)
        
        if manager.state == GameState.PLAYER_TURN:
            inv = hero.getInventory()
            COLS = 4
            BTN_W, BTN_H, BTN_PAD = 220, 55, 12
            skills = manager.hero.getSkills()
            rows_needed = (len(skills) + COLS - 1) // COLS
            grid_h = rows_needed * BTN_H + (rows_needed - 1) * BTN_PAD
            grid_start_y = HEIGHT - grid_h - 30

            # ── Potion buttons: fixed row 10px above spell grid ──────────────
            POT_W, POT_H = 180, 45
            pot_y = grid_start_y - POT_H - 10

            hp_count = inv.get("Health Potion", 0)
            hp_btn = Button(WIDTH//2 - POT_W - 10, pot_y, POT_W, POT_H,
                            f"HP Potion  x{hp_count}", font_small,
                            tooltip_text="Heals 30 HP",
                            color=(110, 20, 20), hover_color=(160, 40, 40),
                            font_size=SZ_SMALL)
            hp_btn.action = ('use_hp_potion', None)
            if hp_count == 0 or hero.hp >= hero.maxHp:
                hp_btn.disabled = True
            buttons.append(hp_btn)

            mp_count = inv.get("Mana Potion", 0)
            mp_btn = Button(WIDTH//2 + 10, pot_y, POT_W, POT_H,
                            f"MP Potion  x{mp_count}", font_small,
                            tooltip_text="Restores 20 MP",
                            color=(20, 20, 110), hover_color=(40, 40, 160),
                            font_size=SZ_SMALL)
            mp_btn.action = ('use_mp_potion', None)
            if mp_count == 0 or hero.mp >= hero.maxMp:
                mp_btn.disabled = True
            buttons.append(mp_btn)

            # ── Spell grid ───────────────────────────────────────────────────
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
                btn = Button(bx, by, BTN_W, BTN_H, name, font_med, tooltip_text=tt, font_size=SZ_MED)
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
                
                btn = Button(bx, by, 280, 50, name, font_med, tooltip_text=tt, color=color, font_size=SZ_MED)
                btn.action = ('select_skill', skill_no)
                buttons.append(btn)

            # Confirm button
            confirm_btn = Button(WIDTH//2 - 150, HEIGHT - 120, 300, 50, "Confirm Selection", font_med, color=(100, 40, 40), font_size=SZ_MED)
            if selected_skill is None:
                confirm_btn.disabled = True
            else:
                confirm_btn.action = ('confirm_skill', selected_skill)
            buttons.append(confirm_btn)
            
        elif manager.state == GameState.LOOT:
            if manager.pending_loot:
                item_key = manager.pending_loot[0]
                item_name  = itemIndex[item_key][0]
                item_type  = itemIndex[item_key][1]
                effect_val = itemIndex[item_key][2]
                tt = item_type.replace('_', ' ').title()
                if effect_val > 0:
                    tt += f"  |  +{effect_val}"
                take_btn = Button(WIDTH//2 - 230, HEIGHT//2 + 60, 200, 55, "Take", font_med,
                                  tooltip_text=tt, color=(30, 100, 30), hover_color=(50, 160, 50), font_size=SZ_MED)
                take_btn.action = ('take_loot', None)
                skip_btn = Button(WIDTH//2 + 30,  HEIGHT//2 + 60, 200, 55, "Skip", font_med,
                                  color=(100, 30, 30), hover_color=(160, 50, 50), font_size=SZ_MED)
                skip_btn.action = ('skip_loot', None)
                buttons.extend([take_btn, skip_btn])

        elif manager.state in [GameState.ENCOUNTER_INFO, GameState.ENEMY_TURN, GameState.REST]:
            continue_btn.action = ('continue', None)
            buttons.append(continue_btn)

        elif manager.state == GameState.GAME_OVER:
            ret_btn = Button(WIDTH//2 - 150, int(HEIGHT * 0.75), 300, 60,
                             "Return to Title", font_med,
                             color=(80, 20, 20), hover_color=(130, 40, 40), font_size=SZ_MED)
            ret_btn.action = ('return_to_title', None)
            buttons.append(ret_btn)

        elif manager.state == GameState.VICTORY:
            ret_btn = Button(WIDTH//2 - 150, int(HEIGHT * 0.75), 300, 60,
                             "Return to Title", font_med,
                             color=(120, 90, 20), hover_color=(170, 130, 30), font_size=SZ_MED)
            ret_btn.action = ('return_to_title', None)
            buttons.append(ret_btn)

        elif manager.state == GameState.ENEMY_FELLED:
            next_btn = Button(WIDTH//2 - 150, HEIGHT - 110, 300, 60, "Next  ▶", font_med,
                              color=(150, 120, 20), hover_color=(200, 165, 30), font_size=SZ_MED)
            next_btn.action = ('enemy_felled_next', None)
            buttons.append(next_btn)

        elif manager.state == GameState.START:
            BTN_W, BTN_H = 300, 62
            btn_x = WIDTH // 2 - BTN_W // 2
            btn_start_y = int(HEIGHT * 0.57)
            start_btn = Button(btn_x, btn_start_y, BTN_W, BTN_H, "Start", font_med,
                               color=(50, 120, 55), hover_color=(70, 175, 80), font_size=SZ_MED)
            start_btn.action = ('start_game', None)
            buttons.append(start_btn)
            cont_btn = Button(btn_x, btn_start_y + BTN_H + 18, BTN_W, BTN_H, "Continue", font_med,
                              color=(50, 50, 50), hover_color=(50, 50, 50), font_size=SZ_MED)
            cont_btn.disabled = True
            buttons.append(cont_btn)
            quit_btn = Button(btn_x, btn_start_y + (BTN_H + 18) * 2, BTN_W, BTN_H, "Quit", font_med,
                              color=(120, 40, 40), hover_color=(175, 60, 60), font_size=SZ_MED)
            quit_btn.action = ('exit', None)
            buttons.append(quit_btn)

        # Inventory button — hidden on title screen
        if manager.state != GameState.START:
            inv_label = f"Inventory ({sum(hero.getInventory().values()) if hero.getInventory() else 0})"
            inv_btn = Button(WIDTH - 230, 12, 210, 36, inv_label, font_small,
                             color=(60, 60, 100), hover_color=(90, 90, 150), font_size=SZ_SMALL)
            inv_btn.action = ('toggle_inventory', None)
            buttons.append(inv_btn)

        # ── Lock ALL game buttons while an animation plays or game is paused ─────
        if battle_anim.animating or paused:
            for btn in buttons:
                btn.disabled = True

        # ── Build pause menu buttons ──────────────────────────────────────
        pause_buttons = []
        if paused:
            PBTN_W, PBTN_H, PBTN_GAP = 320, 55, 14
            pbx = WIDTH  // 2 - PBTN_W // 2
            pby = HEIGHT // 2 - 90
            _pdefs = [
                ("Resume",         (50, 50, 120), (80,  80, 180), 'pause_resume'),
                ("Save & Quit",    (45, 45,  45), (45,  45,  45), 'pause_save_quit'),
                ("Save & Return",  (45, 45,  45), (45,  45,  45), 'pause_save_title'),
                ("Quit",           (120, 40, 40), (175, 60,  60), 'pause_quit'),
            ]
            for i, (label, col, hcol, act) in enumerate(_pdefs):
                pb = Button(pbx, pby + i * (PBTN_H + PBTN_GAP), PBTN_W, PBTN_H,
                            label, font_med, color=col, hover_color=hcol, font_size=SZ_MED)
                pb.action = (act, None)
                if act in ('pause_save_quit', 'pause_save_title'):
                    pb.disabled = True
                pause_buttons.append(pb)

        # Event Handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # Escape key toggles pause (disabled on title screen)
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if manager.state != GameState.START:
                    paused = not paused
                    show_inventory = False

            # Route input: pause menu buttons vs game buttons
            if paused:
                for btn in pause_buttons:
                    if btn.handle_event(event):
                        if btn.action:
                            action_type, _ = btn.action
                            if action_type == 'pause_resume':
                                paused = False
                            elif action_type == 'pause_save_quit':
                                pass  # placeholder — save system coming in save-system branch
                            elif action_type == 'pause_save_title':
                                pass  # placeholder
                            elif action_type == 'pause_quit':
                                sys.exit()
            else:
                for btn in buttons:
                    if btn.handle_event(event):
                        if btn.action:
                            action_type, val = btn.action
                            if action_type == 'skill':
                                # Defer damage until attack animation lands
                                skill_val = val
                                def _on_hit(sv=skill_val):
                                    manager.player_attack(sv)
                                    # If the enemy is now dead, play flash on them
                                    if manager.state != GameState.ENEMY_TURN:
                                        battle_anim.enemy.flash(
                                            color=(255, 20, 20), duration_ms=200
                                        )
                                battle_anim.trigger_player_attack(_on_hit)
                                show_inventory = False
                            elif action_type == 'use_hp_potion':
                                manager.use_item("Health Potion")
                            elif action_type == 'use_mp_potion':
                                manager.use_item("Mana Potion")
                            elif action_type == 'continue':
                                if manager.state == GameState.ENCOUNTER_INFO:
                                    manager.state = GameState.PLAYER_TURN
                                    # New encounter — ensure enemy sprite is fresh/idling
                                    new_enemy = make_enemy_animator()
                                    battle_anim.reset_for_new_encounter(new_enemy)
                                elif manager.state == GameState.ENEMY_TURN:
                                    def _on_enemy_hit():
                                        manager.enemy_attack()
                                        # Flash hero red if they took damage
                                        if manager.state != GameState.GAME_OVER:
                                            battle_anim.hero.flash(
                                                color=(255, 20, 20), duration_ms=200
                                            )
                                    battle_anim.trigger_enemy_attack(_on_enemy_hit)
                                elif manager.state == GameState.REST:
                                    manager.heal_rest()
                            elif action_type == 'take_loot':
                                manager.take_loot()
                            elif action_type == 'skip_loot':
                                manager.skip_loot()
                            elif action_type == 'toggle_inventory':
                                show_inventory = not show_inventory
                            elif action_type == 'select_skill':
                                selected_skill = val
                            elif action_type == 'confirm_skill':
                                manager.learn_skill(val)
                                selected_skill = None
                            elif action_type == 'exit':
                                running = False
                            elif action_type == 'start_game':
                                manager.advance_chamber()
                            elif action_type == 'enemy_felled_next':
                                manager.resolve_enemy_felled()
                                # Immediately swap in a fresh enemy sprite so ENCOUNTER_INFO
                                # doesn't display the previous enemy's dead animation
                                battle_anim.reset_for_new_encounter(make_enemy_animator())
                            elif action_type == 'return_to_title':
                                # Full game reset — rebuild map, hero, animators
                                myMap2 = Map()
                                myMap2.createMap()
                                hero = Hero(100, 100, [], {}, "Clancy", "Mage")
                                hero.name = "Klanxi"
                                manager = GameManager(myMap2.getMap(), hero)
                                battle_anim = BattleAnimator(
                                    make_hero_animator(), make_enemy_animator(),
                                    hero_home    = (HERO_HOME_X,  BATTLE_Y),
                                    enemy_home   = (ENEMY_HOME_X, BATTLE_Y),
                                    hero_target  = (HERO_TGT_X,   BATTLE_Y),
                                    enemy_target = (ENEMY_TGT_X,  BATTLE_Y),
                                )
                                selected_skill = None
                                show_inventory = False
                                paused         = False

        # Rendering
        if bg_image:
            screen.blit(bg_image, (0, 0))
            screen.blit(overlay, (0, 0))
        else:
            screen.fill(BG_COLOR)

        # ── Draw battle sprites (hero left, enemy right) ─────────────────────
        # Only render sprites when in an active battle or encounter state
        if manager.state in (
            GameState.PLAYER_TURN, GameState.ENEMY_TURN,
            GameState.ENCOUNTER_INFO, GameState.ENEMY_FELLED,
            GameState.GAME_OVER, GameState.VICTORY,
        ):
            battle_anim.draw(screen)

        if manager.state == GameState.START:
            # ── Title Screen ─────────────────────────────────────────────────
            t        = pygame.time.get_ticks()
            title_cx = WIDTH // 2
            title_y  = int(HEIGHT * 0.38)

            # Pulsing glow (additive blending at slight offsets)
            glow_v   = int(30 + 22 * math.sin(t / 500))
            glow_col = (glow_v, glow_v * 3, min(255, glow_v * 5))
            gw_s, gr_s = title_ft.render("Spell Spark", fgcolor=glow_col, size=SZ_TITLE)
            gr_s.center = (title_cx, title_y)
            for dx, dy in [(-5,0),(5,0),(0,-5),(0,5),(-4,-4),(4,4),(-4,4),(4,-4)]:
                screen.blit(gw_s, gr_s.move(dx, dy), special_flags=pygame.BLEND_RGBA_ADD)

            # Drop shadow
            shd_s, shd_r  = title_ft.render("Spell",  fgcolor=(0, 0, 0), size=SZ_TITLE)
            shd_k, shd_rk = title_ft.render(" Spark", fgcolor=(0, 0, 0), size=SZ_TITLE)
            total_w = shd_r.width + shd_rk.width
            shd_r.topleft  = (title_cx - total_w // 2 + 4, title_y - shd_r.height // 2 + 4)
            shd_rk.topleft = (shd_r.right, title_y - shd_rk.height // 2 + 4)
            screen.blit(shd_s, shd_r)
            screen.blit(shd_k, shd_rk)

            # "Spell" in gold, "Spark" in electric cyan
            sp_s, sp_r = title_ft.render("Spell",  fgcolor=(255, 215,   0), size=SZ_TITLE)
            sk_s, sk_r = title_ft.render(" Spark", fgcolor=( 80, 210, 255), size=SZ_TITLE)
            total_w = sp_r.width + sk_r.width
            sp_r.topleft = (title_cx - total_w // 2, title_y - sp_r.height // 2)
            sk_r.topleft = (sp_r.right,              title_y - sk_r.height // 2)
            screen.blit(sp_s, sp_r)
            screen.blit(sk_s, sk_r)

            # Subtitle
            ft_render(ft, "An epic dungeon adventure", SZ_MED, (160, 160, 185),
                      screen, (title_cx, title_y + SZ_TITLE // 2 + 30), center=True)

        else:
            # Hero Stats (Top Left)
            ft_render(ft, f"Hero: {hero.name} | HP: {max(0, hero.hp)}/{hero.maxHp} | MP: {max(0, hero.mp)}/{hero.maxMp}",
                      SZ_MED, (50, 220, 70), screen, (20, 20))

            # Enemy Info / State Header (Top Center)
            if manager.state == GameState.ENEMY_FELLED and manager.current_encounter:
                ft_render(ft, f"⚔  {manager.current_encounter.getType()}  Felled!",
                          SZ_LARGE, (255, 215, 0), screen, (WIDTH//2, 80), center=True)
            elif manager.state == GameState.LEVEL_UP_SKILLS:
                ft_render(ft, "⭐  Level Up!",
                          SZ_LARGE, (255, 215, 0), screen, (WIDTH//2, 80), center=True)
            elif manager.current_encounter and hasattr(manager.current_encounter, 'hp'):
                ft_render(ft, f"Enemy ({manager.current_encounter.getType()}) HP: {max(0, manager.current_encounter.hp)}",
                          SZ_LARGE, (255, 60, 60), screen, (WIDTH//2, 80), center=True)
            elif manager.state == GameState.REST:
                ft_render(ft, "Rest Chamber", SZ_LARGE, (50, 255, 255), screen, (WIDTH//2, 80), center=True)

            # Combat Log (Middle)
            if manager.combat_log:
                ft_render(ft, manager.combat_log[0],
                          SZ_MED, TEXT_COLOR, screen, (WIDTH//2, 140), center=True)

        # Draw Buttons
        active_tooltip = None
        for btn in buttons:
            btn.draw(screen)
            if btn.is_hovered and not btn.disabled and btn.tooltip_text:
                active_tooltip = btn.tooltip_text

        # Draw tooltip last so it's on top
        if active_tooltip:
            tooltip.draw(screen, active_tooltip, pygame.mouse.get_pos())

        # ── Loot Screen: show current pending item ──────────────────────────
        if manager.state == GameState.LOOT and manager.pending_loot:
            item_key  = manager.pending_loot[0]
            item_name = itemIndex[item_key][0]
            item_type = itemIndex[item_key][1].replace('_', ' ').title()
            remaining = len(manager.pending_loot)

            ft_render(ft, "LOOT DROP", SZ_LARGE + 4, (255, 210, 50),  screen, (WIDTH//2, HEIGHT//2 - 130), center=True)
            ft_render(ft, item_name,   SZ_LARGE,     (255, 255, 255),   screen, (WIDTH//2, HEIGHT//2 - 70),  center=True)
            ft_render(ft, f"[ {item_type} ]", SZ_SMALL, (180, 180, 180), screen, (WIDTH//2, HEIGHT//2 - 30), center=True)
            if itemIndex[item_key][2] > 0:
                ft_render(ft, f"+{itemIndex[item_key][2]} restored on use",
                          SZ_SMALL, (100, 220, 100), screen, (WIDTH//2, HEIGHT//2 + 10), center=True)
            ft_render(ft, f"{remaining} item(s) remaining",
                      SZ_SMALL, (130, 130, 130), screen, (WIDTH//2, HEIGHT//2 + 130), center=True)

        # ── General Log (Bottom) ─────────────────────────────────────────────
        log_y = HEIGHT - 30
        for log_msg in manager.general_log[:2]:
            ft_render(ft, f"> {log_msg}", SZ_SMALL, (160, 160, 160), screen, (20, log_y))
            log_y -= 24

        # ── Inventory Overlay ────────────────────────────────────────────────
        if show_inventory:
            inv = hero.getInventory()
            panel_w, panel_h = 360, max(120, 60 + len(inv) * 30)
            panel_x = WIDTH - panel_w - 20
            panel_y = 55
            panel_surf = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
            panel_surf.fill((20, 20, 40, 220))
            screen.blit(panel_surf, (panel_x, panel_y))
            pygame.draw.rect(screen, (90, 90, 150), (panel_x, panel_y, panel_w, panel_h), 2)

            ft_render(ft, "Inventory", SZ_MED, (200, 200, 255), screen, (panel_x + panel_w//2, panel_y + 8), center=True)

            if not inv:
                ft_render(ft, "(empty)", SZ_SMALL, (130, 130, 130), screen, (panel_x + 16, panel_y + 40))
            else:
                row_y = panel_y + 40
                for item_name, count in inv.items():
                    ft_render(ft, f"  {item_name}  x{count}", SZ_SMALL, (220, 220, 220), screen, (panel_x + 10, row_y))
                    row_y += 28

        # ── Victory overlay ──────────────────────────────────────────────────
        if manager.state == GameState.VICTORY:
            vic_film = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            vic_film.fill((100, 70, 0, 140))
            screen.blit(vic_film, (0, 0))

            cx    = WIDTH // 2
            vic_y = int(HEIGHT * 0.25)

            for col, off in [((0, 0, 0), 4), ((255, 215, 0), 0)]:
                gs, gr = title_ft.render("Congratulations!", fgcolor=col, size=SZ_TITLE - 10)
                gr.center = (cx + off, vic_y + off)
                screen.blit(gs, gr)

            ft_render(ft, "You have conquered the dungeon!", SZ_LARGE, (255, 240, 180),
                      screen, (cx, vic_y + SZ_TITLE // 2 + 20), center=True)
            
            # TODO: display run stats here (level, damage dealt, chambers cleared)

        # ── Game Over overlay (drawn before pause so pause can stack on top) ───────
        if manager.state == GameState.GAME_OVER:
            go_film = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            go_film.fill((100, 0, 0, 155))
            screen.blit(go_film, (0, 0))

            cx   = WIDTH // 2
            go_y = int(HEIGHT * 0.25)

            # "GAME OVER" — shadow then crimson main
            for col, off in [((0, 0, 0), 4), ((220, 40, 40), 0)]:
                gs, gr = title_ft.render("GAME OVER", fgcolor=col, size=SZ_TITLE)
                gr.center = (cx + off, go_y + off)
                screen.blit(gs, gr)

            ft_render(ft, "Your quest has ended...", SZ_MED, (200, 130, 130),
                      screen, (cx, go_y + SZ_TITLE // 2 + 30), center=True)

        # ── Pause overlay (always drawn last, over everything) ─────────────────
        if paused:
            # Dark film over whole screen
            pause_film = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pause_film.fill((0, 0, 0, 180))
            screen.blit(pause_film, (0, 0))

            # Centred panel
            PNL_W, PNL_H = 420, 420
            pnl_x = WIDTH  // 2 - PNL_W // 2
            pnl_y = HEIGHT // 2 - PNL_H // 2
            pnl_surf = pygame.Surface((PNL_W, PNL_H), pygame.SRCALPHA)
            pnl_surf.fill((18, 18, 32, 240))
            screen.blit(pnl_surf, (pnl_x, pnl_y))
            pygame.draw.rect(screen, (100, 100, 170),
                             (pnl_x, pnl_y, PNL_W, PNL_H), 2, border_radius=10)

            # "─  Paused  ─" heading
            ft_render(ft, "──  Paused  ──", SZ_LARGE, (200, 200, 255),
                      screen, (WIDTH // 2, pnl_y + 34), center=True)

            # Hint: Escape to resume
            ft_render(ft, "press Escape to resume", SZ_SMALL, (100, 100, 130),
                      screen, (WIDTH // 2, pnl_y + PNL_H - 22), center=True)

            # Pause buttons
            for btn in pause_buttons:
                btn.draw(screen)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
