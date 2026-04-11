import pygame
import pygame.freetype

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _render_text(font, text, size, color):
    """
    Unified text render that works with both pygame.freetype.Font objects
    (which are preferred) and legacy pygame.font.Font objects.
    Returns a (surface, rect) tuple.
    """
    if isinstance(font, pygame.freetype.Font):
        surf, rect = font.render(text, fgcolor=color, size=size)
        return surf, rect
    else:
        surf = font.render(text, True, color)
        return surf, surf.get_rect()


# ---------------------------------------------------------------------------
# Tooltip
# ---------------------------------------------------------------------------

class Tooltip:
    RADIUS = 8
    BG      = (18, 18, 28, 230)
    BORDER  = (160, 160, 200, 200)
    FG      = (240, 240, 240)

    def __init__(self, font, size=16, padding=8):
        self.font    = font
        self.size    = size
        self.padding = padding

    def draw(self, surface, text, pos):
        lines = text.split('\n')
        rendered = []
        for line in lines:
            surf, _ = _render_text(self.font, line, self.size, self.FG)
            rendered.append(surf)

        max_w   = max(s.get_width()  for s in rendered)
        total_h = sum(s.get_height() for s in rendered)
        p       = self.padding
        r       = self.RADIUS

        rect = pygame.Rect(pos[0] + 14, pos[1] + 14,
                           max_w + p * 2, total_h + p * 2)

        # Keep on screen
        if rect.right  > surface.get_width():  rect.right  = surface.get_width()  - 4
        if rect.bottom > surface.get_height(): rect.bottom = surface.get_height() - 4

        # Background
        bg_surf = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(bg_surf, self.BG,     pygame.Rect(0, 0, *rect.size), border_radius=r)
        pygame.draw.rect(bg_surf, self.BORDER, pygame.Rect(0, 0, *rect.size), 1, border_radius=r)
        surface.blit(bg_surf, rect.topleft)

        # Text
        y = rect.y + p
        for surf in rendered:
            surface.blit(surf, (rect.x + p, y))
            y += surf.get_height()


# ---------------------------------------------------------------------------
# Button
# ---------------------------------------------------------------------------

class Button:
    RADIUS = 12

    def __init__(self, x, y, width, height, text, font,
                 tooltip_text="",
                 color=(70, 70, 70), hover_color=(100, 100, 100),
                 font_size=20):
        self.rect          = pygame.Rect(x, y, width, height)
        self.text          = text
        self.font          = font
        self.font_size     = font_size
        self.tooltip_text  = tooltip_text
        self.color         = color
        self.hover_color   = hover_color
        self.disabled_color= (30, 30, 35)
        self.disabled      = False
        self.action        = None
        self.is_hovered    = self.rect.collidepoint(pygame.mouse.get_pos())

    # ------------------------------------------------------------------
    def draw(self, surface):
        r    = self.RADIUS
        rect = self.rect
        W, H = rect.width, rect.height

        if self.disabled:
            base   = self.disabled_color
            border = (70, 70, 80)
            fg     = (110, 110, 110)
        elif self.is_hovered:
            base   = self.hover_color
            border = (255, 255, 255)
            fg     = (255, 255, 255)
        else:
            base   = self.color
            border = (160, 160, 190)
            fg     = (255, 255, 255)

        btn = pygame.Surface((W, H), pygame.SRCALPHA)

        # ── Drop shadow (slightly offset, drawn to main surface before btn) ──
        sh = pygame.Surface((W + 8, H + 8), pygame.SRCALPHA)
        pygame.draw.rect(sh, (0, 0, 0, 80),
                         pygame.Rect(4, 4, W, H), border_radius=r)
        surface.blit(sh, (rect.x - 4, rect.y - 4))

        # ── Body ─────────────────────────────────────────────────────────────
        pygame.draw.rect(btn, (*base, 230),
                         pygame.Rect(0, 0, W, H), border_radius=r)

        # ── Gloss highlight: top ~30% lightened ──────────────────────────────
        if not self.disabled:
            gloss_h = max(6, H * 3 // 10)
            gloss   = pygame.Surface((W, gloss_h), pygame.SRCALPHA)
            for i in range(gloss_h):
                alpha = int(70 * (1 - i / gloss_h))
                pygame.draw.line(gloss, (255, 255, 255, alpha), (r, i), (W - r, i))
            # clip the gloss to the rounded shape
            mask = pygame.Surface((W, gloss_h), pygame.SRCALPHA)
            pygame.draw.rect(mask, (255, 255, 255, 255),
                             pygame.Rect(0, 0, W, gloss_h * 2), border_radius=r)
            gloss.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
            btn.blit(gloss, (0, 0))

        # ── Border ───────────────────────────────────────────────────────────
        pygame.draw.rect(btn, (*border, 200),
                         pygame.Rect(0, 0, W, H), 2, border_radius=r)

        surface.blit(btn, rect.topleft)

        # ── Label (centred, freetype anti-aliased) ───────────────────────────
        txt_surf, txt_rect = _render_text(self.font, self.text, self.font_size, fg)
        txt_rect.center = rect.center
        surface.blit(txt_surf, txt_rect)

    # ------------------------------------------------------------------
    def handle_event(self, event):
        if self.disabled:
            return False
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.rect.collidepoint(event.pos):
                return True
        return False
