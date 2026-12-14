from mara_wa7ed_sa3edy import *

class AllSprites(pygame.sprite.Group):
    def __init__(self, *sprites):
        super().__init__(*sprites)
        self.display_surface = pygame.display.get_surface()

    
    def draw(self, pos):
        target_pos = -pygame.Vector2(pos) + pygame.Vector2(
            WINDOW_WIDTH / 2,
            WINDOW_HEIGHT / 2
        )

        ground_sprites = [
            sprite for sprite in self.sprites()
            if hasattr(sprite, "ground")
        ]

        rugs_sprites = [
            sprite for sprite in self.sprites()
            if hasattr(sprite,"rug")
        ]

        broken_glass_sprites = [
            sprite for sprite in self.sprites()
            if hasattr(sprite,"glass")
        ]

        object_sprites = [
            sprite for sprite in self.sprites()
            if not hasattr(sprite, "ground") and not hasattr(sprite,"rug") and not hasattr(sprite,"glass")
        ]

        # Draw ground.
        for sprite in sorted(
            ground_sprites,
            key=lambda sprite: sprite.rect.centery
        ):
            self.display_surface.blit(
                sprite.image,
                sprite.rect.topleft + target_pos
            )

        for sprite in sorted(
            rugs_sprites,
            key=lambda sprite: sprite.rect.centery
        ):
            self.display_surface.blit(
                sprite.image,
                sprite.rect.topleft + target_pos
            )

        for sprite in sorted(
            broken_glass_sprites,
            key=lambda sprite: sprite.rect.centery
        ):
            self.display_surface.blit(
                sprite.image,
                sprite.rect.topleft + target_pos
            )

        # Draw enemy vision cones.
        for sprite in self.sprites():
            if hasattr(sprite, "draw_fov"):
                sprite.draw_fov(self.display_surface, target_pos)

        # Draw objects and characters.
        sorted_objects = sorted(
            object_sprites,
            key=lambda sprite: sprite.rect.centery
        )
        for sprite in sorted_objects:
            if not getattr(sprite, "goal", False):
                self.display_surface.blit(
                    sprite.image,
                    sprite.rect.topleft + target_pos
                )

        # Draw the goal marker above the exit door.
        for sprite in sorted_objects:
            if getattr(sprite, "goal", False):
                self.display_surface.blit(
                    sprite.image,
                    sprite.rect.topleft + target_pos
                )
