"""
src/sprites.py
--------------
Sprite animation and battle choreography system.

Classes
-------
AnimState      – Enum of animation states used in battle.
SpriteAnimator – Loads a sprite sheet, manages frame playback, draw.
BattleAnimator – Coordinates hero + enemy movement / hit reactions.
"""

import pygame
from enum import Enum, auto


# ---------------------------------------------------------------------------
# Animation state enum
# ---------------------------------------------------------------------------

class AnimState(Enum):
    IDLE   = auto()
    RUN    = auto()   # used for the slide-forward / slide-back movement
    ATTACK = auto()
    HURT   = auto()
    DIE    = auto()


# ---------------------------------------------------------------------------
# Timing constants (milliseconds) – total sequence ≈ 850 ms
# ---------------------------------------------------------------------------

SLIDE_FWD_MS   = 200   # slide toward opponent
ATTACK_HOLD_MS = 300   # attack animation play time
HIT_FLASH_MS   = 150   # target flash duration
SLIDE_BACK_MS  = 200   # return to home position


# ---------------------------------------------------------------------------
# SpriteAnimator
# ---------------------------------------------------------------------------

class SpriteAnimator:
    """
    Loads a sprite sheet and plays frame-based animations.

    Parameters
    ----------
    sheet_path : str
        Path to the PNG sprite sheet.
    frame_w, frame_h : int
        Pixel dimensions of a single frame on the sheet.
    animations : dict[AnimState, (row, num_frames, fps)]
        Maps each AnimState to the sheet row, frame count, and playback FPS.
    flip : bool
        If True, all frames are flipped horizontally on load.
    scale : int or float
        Uniform scale factor applied to every frame.
    """

    def __init__(self, sheet_path, frame_w, frame_h, animations,
                 flip=False, scale=1):
        raw = pygame.image.load(sheet_path).convert_alpha()

        self._frames    = {}   # AnimState -> list[Surface]
        self._fps       = {}   # AnimState -> fps
        self._looping   = {}   # AnimState -> bool

        # One-shot animations that trigger on_complete when done
        ONE_SHOT = {AnimState.ATTACK, AnimState.HURT, AnimState.DIE}

        for state, (row, n_frames, fps) in animations.items():
            frames = []
            for col in range(n_frames):
                rect  = pygame.Rect(col * frame_w, row * frame_h, frame_w, frame_h)
                frame = raw.subsurface(rect).copy()
                if flip:
                    frame = pygame.transform.flip(frame, True, False)
                if scale != 1:
                    new_w = int(frame_w  * scale)
                    new_h = int(frame_h  * scale)
                    frame = pygame.transform.scale(frame, (new_w, new_h))
                frames.append(frame)

            self._frames[state]  = frames
            self._fps[state]     = fps
            self._looping[state] = state not in ONE_SHOT

        # Runtime state
        self._state       = AnimState.IDLE
        self._frame_idx   = 0
        self._elapsed_ms  = 0.0
        self._on_complete = None   # called once when a one-shot finishes

        # Flash / tint effect (hit reaction for sprites without hurt anim)
        self._flash_ms      = 0.0   # remaining flash time
        self._flash_color   = None  # (R,G,B) tint overlay or None

        self.frame_w = int(frame_w  * scale)
        self.frame_h = int(frame_h  * scale)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def set_state(self, state: AnimState, on_complete=None):
        """Switch to a new animation state. One-shot states call on_complete."""
        if state == self._state and self._looping.get(state, True):
            return   # already playing, no restart for looping anims
        self._state       = state
        self._frame_idx   = 0
        self._elapsed_ms  = 0.0
        self._on_complete = on_complete

    def flash(self, color=(255, 80, 80), duration_ms=HIT_FLASH_MS):
        """Briefly tint the sprite to indicate a hit."""
        self._flash_color = color
        self._flash_ms    = duration_ms

    def update(self, dt_ms: float):
        """Advance animation timers. dt_ms is elapsed time in milliseconds."""
        # Update flash
        if self._flash_ms > 0:
            self._flash_ms = max(0.0, self._flash_ms - dt_ms)
            if self._flash_ms <= 0:
                self._flash_color = None

        # Advance frame
        frames = self._frames.get(self._state, [])
        if not frames:
            return

        ms_per_frame = 1000.0 / max(1, self._fps[self._state])
        self._elapsed_ms += dt_ms

        if self._elapsed_ms >= ms_per_frame:
            self._elapsed_ms -= ms_per_frame
            if self._looping[self._state]:
                self._frame_idx = (self._frame_idx + 1) % len(frames)
            else:
                if self._frame_idx < len(frames) - 1:
                    self._frame_idx += 1
                else:
                    # One-shot finished
                    cb = self._on_complete
                    self._on_complete = None
                    if cb:
                        cb()

    def draw(self, surface: pygame.Surface, center_pos: tuple):
        """Draw the current frame centred on center_pos."""
        frames = self._frames.get(self._state, [])
        if not frames:
            return

        frame = frames[self._frame_idx]

        # Apply flash tint if active
        if self._flash_color and self._flash_ms > 0:
            tinted = frame.copy()
            tint   = pygame.Surface(tinted.get_size(), pygame.SRCALPHA)
            alpha  = int(180 * (self._flash_ms / HIT_FLASH_MS))
            tint.fill((*self._flash_color, alpha))
            tinted.blit(tint, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
            frame  = tinted

        rect        = frame.get_rect()
        rect.center = center_pos
        surface.blit(frame, rect)


# ---------------------------------------------------------------------------
# BattleAnimator – coordinates the full attack sequence
# ---------------------------------------------------------------------------

class BattleAnimator:
    """
    Manages hero + enemy positions, idle loops, and the attack choreography.

    The full attack sequence (hero attacking) runs like this:
      1. Slide hero forward  (SLIDE_FWD_MS)
      2. Play hero ATTACK anim  (ATTACK_HOLD_MS)
      3. Flash / hurt enemy  (HIT_FLASH_MS  — overlaps with step 2 end)
      4. Resolve damage via callback
      5. Slide hero back  (SLIDE_BACK_MS)
      6. Both return to IDLE

    The enemy's attack sequence is the mirror of the above.

    Parameters
    ----------
    hero_anim   : SpriteAnimator  (Adventurer sheet)
    enemy_anim  : SpriteAnimator  (Ghoul sheet)
    hero_home   : (x, y)   pixel centre of hero rest position
    enemy_home  : (x, y)   pixel centre of enemy rest position
    hero_target : (x, y)   where hero slides to when attacking
    enemy_target: (x, y)   where enemy slides to when attacking
    """

    # Sequence step constants
    _IDLE        = "idle"
    _SLIDE_FWD   = "slide_fwd"
    _ATTACKING   = "attacking"
    _SLIDE_BACK  = "slide_back"

    def __init__(self, hero_anim, enemy_anim,
                 hero_home, enemy_home,
                 hero_target, enemy_target):
        self.hero   = hero_anim
        self.enemy  = enemy_anim

        self._hero_home    = pygame.Vector2(hero_home)
        self._enemy_home   = pygame.Vector2(enemy_home)
        self._hero_target  = pygame.Vector2(hero_target)
        self._enemy_target = pygame.Vector2(enemy_target)

        # Current draw positions (start at home)
        self._hero_pos  = pygame.Vector2(hero_home)
        self._enemy_pos = pygame.Vector2(enemy_home)

        # Sequence tracking
        self._step        = self._IDLE
        self._timer_ms    = 0.0
        self._attacker    = None   # "hero" or "enemy"
        self._dmg_cb      = None   # called once when hit lands

        # Public flag — main loop uses this to lock buttons
        self.animating    = False

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def trigger_player_attack(self, on_damage_resolve):
        """Start the hero-attacks-enemy animation sequence."""
        if self.animating:
            return
        self._start_sequence("hero", on_damage_resolve)

    def trigger_enemy_attack(self, on_damage_resolve):
        """Start the enemy-attacks-hero animation sequence."""
        if self.animating:
            return
        self._start_sequence("enemy", on_damage_resolve)

    def update(self, dt_ms: float):
        """Call every frame. Advances positions and timers."""
        # Always update sub-animators
        self.hero.update(dt_ms)
        self.enemy.update(dt_ms)

        if self._step == self._IDLE:
            return

        self._timer_ms += dt_ms

        if self._step == self._SLIDE_FWD:
            t = min(1.0, self._timer_ms / SLIDE_FWD_MS)
            self._move_attacker(t)
            if t >= 1.0:
                self._begin_attack()

        elif self._step == self._ATTACKING:
            # Damage fires after attack hold time
            if self._timer_ms >= ATTACK_HOLD_MS and self._dmg_cb:
                cb = self._dmg_cb
                self._dmg_cb = None
                cb()
                self._hit_target()

            if self._timer_ms >= ATTACK_HOLD_MS + HIT_FLASH_MS:
                self._begin_slide_back()

        elif self._step == self._SLIDE_BACK:
            t = min(1.0, self._timer_ms / SLIDE_BACK_MS)
            self._retreat_attacker(t)
            if t >= 1.0:
                self._end_sequence()

    def draw(self, surface: pygame.Surface):
        """Draw hero and enemy at their current positions."""
        self.hero.draw(surface,  (int(self._hero_pos.x),  int(self._hero_pos.y)))
        self.enemy.draw(surface, (int(self._enemy_pos.x), int(self._enemy_pos.y)))

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _start_sequence(self, attacker: str, on_damage_resolve):
        self._attacker  = attacker
        self._dmg_cb    = on_damage_resolve
        self._step      = self._SLIDE_FWD
        self._timer_ms  = 0.0
        self.animating  = True

        # Play run animation on the attacker while sliding
        if attacker == "hero":
            self.hero.set_state(AnimState.RUN)
        else:
            self.enemy.set_state(AnimState.RUN)

    def _move_attacker(self, t: float):
        """Lerp attacker from home → target (t: 0→1)."""
        if self._attacker == "hero":
            self._hero_pos  = self._hero_home.lerp(self._hero_target,  t)
        else:
            self._enemy_pos = self._enemy_home.lerp(self._enemy_target, t)

    def _retreat_attacker(self, t: float):
        """Lerp attacker from target → home (t: 0→1)."""
        if self._attacker == "hero":
            self._hero_pos  = self._hero_target.lerp(self._hero_home,  t)
        else:
            self._enemy_pos = self._enemy_target.lerp(self._enemy_home, t)

    def _begin_attack(self):
        self._step     = self._ATTACKING
        self._timer_ms = 0.0
        if self._attacker == "hero":
            self.hero.set_state(AnimState.ATTACK)
        else:
            self.enemy.set_state(AnimState.ATTACK)

    def _hit_target(self):
        """Trigger hit reaction on the defender."""
        if self._attacker == "hero":
            # Enemy: play hurt animation + red flash overlay
            self.enemy.set_state(AnimState.HURT)
            self.enemy.flash(color=(255, 60, 60), duration_ms=HIT_FLASH_MS)
        else:
            # Hero: play hurt animation + red flash overlay
            self.hero.set_state(AnimState.HURT)
            self.hero.flash(color=(255, 60, 60), duration_ms=HIT_FLASH_MS)

    def _begin_slide_back(self):
        self._step     = self._SLIDE_BACK
        self._timer_ms = 0.0
        if self._attacker == "hero":
            self.hero.set_state(AnimState.RUN)
        else:
            self.enemy.set_state(AnimState.RUN)

    def _end_sequence(self):
        """Reset everything to idle."""
        self._step     = self._IDLE
        self._timer_ms = 0.0
        self.animating = False
        self._attacker = None
        self._dmg_cb   = None

        # Snap positions back to home (eliminate float drift)
        self._hero_pos  = pygame.Vector2(self._hero_home)
        self._enemy_pos = pygame.Vector2(self._enemy_home)

        self.hero.set_state(AnimState.IDLE)
        self.enemy.set_state(AnimState.IDLE)

    # ------------------------------------------------------------------
    # Convenience: reset enemy sprite (new encounter)
    # ------------------------------------------------------------------

    def reset_for_new_encounter(self, enemy_anim: 'SpriteAnimator'):
        """Swap in a new enemy animator when a new encounter starts."""
        self.enemy = enemy_anim
        self._enemy_pos = pygame.Vector2(self._enemy_home)
        self.enemy.set_state(AnimState.IDLE)
