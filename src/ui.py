import pygame

class Tooltip:
    def __init__(self, font, padding=5):
        self.font = font
        self.padding = padding
        self.bg_color = (40, 40, 40)
        self.text_color = (255, 255, 255)
        self.border_color = (200, 200, 200)

    def draw(self, surface, text, pos):
        lines = text.split('\n')
        rendered_lines = [self.font.render(line, True, self.text_color) for line in lines]
        
        # Calculate width and height
        max_width = max(img.get_width() for img in rendered_lines)
        total_height = sum(img.get_height() for img in rendered_lines)

        rect = pygame.Rect(pos[0] + 10, pos[1] + 10, max_width + self.padding*2, total_height + self.padding*2)
        
        # Keep tooltip on screen
        if rect.right > surface.get_width():
            rect.right = surface.get_width() - 5
        if rect.bottom > surface.get_height():
            rect.bottom = surface.get_height() - 5

        pygame.draw.rect(surface, self.bg_color, rect)
        pygame.draw.rect(surface, self.border_color, rect, 1)

        y_offset = rect.y + self.padding
        for img in rendered_lines:
            surface.blit(img, (rect.x + self.padding, y_offset))
            y_offset += img.get_height()

class Button:
    def __init__(self, x, y, width, height, text, font, tooltip_text="", color=(70, 70, 70), hover_color=(100, 100, 100)):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.tooltip_text = tooltip_text
        self.color = color
        self.hover_color = hover_color
        self.disabled_color = (40, 40, 40)
        self.text_color = (255, 255, 255)
        self.disabled = False
        self.action = None
        # Guarantee hover works even if newly created this frame
        self.is_hovered = self.rect.collidepoint(pygame.mouse.get_pos())

    def draw(self, surface):
        current_color = self.disabled_color if self.disabled else (self.hover_color if self.is_hovered else self.color)
        pygame.draw.rect(surface, current_color, self.rect)
        pygame.draw.rect(surface, (200, 200, 200), self.rect, 2)

        text_surf = self.font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def handle_event(self, event):
        if self.disabled:
            return False
            
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
            
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.rect.collidepoint(event.pos):
                return True
        return False
