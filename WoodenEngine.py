import os
import pygame
import random

RUNNING = True

GAME_FOLDER = os.path.dirname(__file__)
SPRITE_FOLDER = os.path.join(GAME_FOLDER, 'Sprites')

FPS = 120
WIDTH = 1920
HEIGHT = 1080
GLOBAL_SCALE = 1
UNIT_SCALE = 56
DEFAULT_UNIT_SCALE = 32

HIT_BOXES = False

LAYERS = {}
OBSTACLES = pygame.sprite.Group()
GAME_OBJECTS = pygame.sprite.Group()
ALL_OBJECTS = pygame.sprite.Group()

PLAYER_START_POS = pygame.Vector2(0, 0)

deltaTime = 0

pressed_keys = 0
click_keys = 0

CAMERA = None
PLAYER = None


class Camera:
    def __init__(self, target=None):
        self.target = target
        self.GLOBAL_POS = pygame.Vector2(0, 0)
        self.local_from_target = pygame.Vector2(0, 0)
        self.updated = False
        self.speed = 5
        self._dir = pygame.Vector2(0, 0)

        self.shake_timer = 0.0
        self.shake_amplitude = 0.0
        self.shake_frequency = 0.0
        self.shake_offset = pygame.math.Vector2(0, 0)
        self._shake_frequency_timer = 0.0
        self._initial_shake_amplitude = 0.0
        self._initial_shake_duration = 1.0

    def get_global_pos(self):
        if not self.updated and self.target:
            self.GLOBAL_POS = self.target.get_pose() - self.local_from_target
            self.updated = True
        return self.GLOBAL_POS + self.shake_offset

    def set_target(self, target):
        if self.target:
            pos = self.target.get_pose()
        else:
            pos = (0, 0)

        self.local_from_target = target.get_pose() - (pos + self.local_from_target)

        if self.local_from_target.length_squared() > 0:
            self._dir = self.local_from_target.normalize()
        else:
            self._dir = pygame.Vector2(0, 0)

        self.target = target
        self.updated = False

    def start_shake(self, duration: float, amplitude: float, frequency: float):
        current_amplitude = self.shake_amplitude * (self.shake_timer / self._initial_shake_duration)
        if current_amplitude < amplitude:
            self.shake_timer = duration
            self.shake_amplitude = amplitude
            self.shake_frequency = frequency

            self._initial_shake_amplitude = amplitude
            self._initial_shake_duration = duration if duration > 0 else 1.0

    def update_shake(self):
        if self.shake_timer <= 0:
            self.shake_offset.x = 0
            self.shake_offset.y = 0
            return

        self.shake_timer -= deltaTime
        self._shake_frequency_timer -= deltaTime

        current_amplitude = self.shake_amplitude * (self.shake_timer / self._initial_shake_duration)

        if self._shake_frequency_timer <= 0 < self.shake_frequency:
            self._shake_frequency_timer = 1.0 / self.shake_frequency

            self.shake_offset.x = random.uniform(-1, 1) * current_amplitude
            self.shake_offset.y = random.uniform(-1, 1) * current_amplitude

        if self.shake_timer <= 0:
            self.shake_offset.x = 0
            self.shake_offset.y = 0

    def update(self):
        _dis = self.local_from_target.length_squared()
        if _dis > 0:
            decrement_amount = self.speed * deltaTime
            if _dis <= decrement_amount * decrement_amount:
                self.local_from_target.x, self.local_from_target.y = (0, 0)
            else:
                self.local_from_target -= self._dir * decrement_amount


class ActiveLayeredUpdates(pygame.sprite.LayeredUpdates):
    def __init__(self, *sprites, **kwargs):
        super().__init__(*sprites, **kwargs)

    def draw(self, surface, bgsurf=None, special_flags=0):
        sprites = self.sprites()

        visible_sprites = [s for s in sprites if getattr(s, 'active', True)]

        for spr in visible_sprites:
            self.spritedict[spr] = surface.blit(spr.image, spr.rect)

        return [self.spritedict[s] for s in visible_sprites]


class TriggerZone:
    def __init__(self, pos, w, h, game_object=None, hit_box_color=(0, 255, 0)):
        self.rect = pygame.Rect(0, 0, w * GLOBAL_SCALE * UNIT_SCALE, h * GLOBAL_SCALE * UNIT_SCALE)

        if self.rect.width == 0 or self.rect.height == 0:
            error("TriggerZone: error - scale 0")

        self.gameObject = game_object
        if game_object:
            game_object.components.append(self)

        self.pos = pos
        self.rect.center = GameObject.convert_pos(self.pos)

        self.hit_box_color = hit_box_color

    def get_pose(self):
        pos = (0, 0)
        if self.gameObject:
            pos = self.gameObject.get_pose()
        return self.pos[0] + pos[0], self.pos[1] + pos[1]

    def update(self):
        self.rect.center = (self.get_pose() - CAMERA.get_global_pos()) * GLOBAL_SCALE * UNIT_SCALE + PLAYER_START_POS
        if HIT_BOXES:
            pygame.draw.rect(LAYERS["Hit_boxes"], self.hit_box_color, self.rect, 5)

    def hits(self, objs):
        hits = pygame.sprite.spritecollide(self, objs, False, pygame.sprite.collide_rect)

        if HIT_BOXES:
            if len(hits) > 0:
                pygame.draw.rect(LAYERS["Hit_boxes"], (255, 0, 0), self.rect, 5)

        return hits


class RigidBody:
    def __init__(self, game_object, resistance=1, physics=True):
        self.gameObject = game_object
        game_object.components.append(self)

        self.velocity = pygame.Vector2((0, 0))
        self.force = pygame.Vector2((0, 0))
        self.normalized_force = pygame.Vector2((0, 0))
        self.resistance = resistance
        self.physics = physics
        self.coll_sides = set()

    def set_velocity(self, speed):
        self.velocity.x, self.velocity.y = speed

    def set_force(self, force):
        if force[0] != 0 or force[1] != 0:
            self.force.x, self.force.y = force
            self.normalized_force = self.force.normalize()

    def update(self):
        velocity = self.velocity + self.force
        if self.physics:
            collisions = pygame.sprite.spritecollide(self.gameObject, OBSTACLES, False,
                                                     GameObject.collide_by_collider)
            self.coll_sides.clear()
            for wall in collisions:
                side = GameObject.get_collision_side(self.gameObject.collider, wall.collider)
                if side:
                    self.coll_sides.add(side)
                if side == "top":
                    if velocity.y < 0:
                        velocity.y = 0
                elif side == "right":
                    if velocity.x > 0:
                        velocity.x = 0
                elif side == "bottom":
                    if velocity.y > 0:
                        velocity.y = 0
                elif side == "left":
                    if velocity.x < 0:
                        velocity.x = 0

        self.gameObject.pos += velocity * deltaTime

        force = self.force.length_squared()
        if force > 0:
            decrement_amount = self.resistance * deltaTime
            if force <= decrement_amount*decrement_amount:
                self.force.x, self.force.y = (0, 0)
            else:
                self.force -= self.normalized_force * decrement_amount


class GameObject(pygame.sprite.Sprite):
    EMPTY = pygame.image.load(os.path.join(SPRITE_FOLDER, "square.png"))
    SHADOW = pygame.image.load(os.path.join(SPRITE_FOLDER, "shadow.png"))

    @staticmethod
    def convert_pos(pos):
        return (pos - CAMERA.get_global_pos()) * UNIT_SCALE + PLAYER_START_POS

    @staticmethod
    def convert_rect_pos(pos):
        return (pos - PLAYER_START_POS) / UNIT_SCALE + CAMERA.get_global_pos()

    @staticmethod
    def collide_by_collider(sprite1, sprite2):
        try:
            return sprite1.collider.colliderect(sprite2.collider)
        except AttributeError:
            return False

    @staticmethod
    def collide_by_hit_box(sprite1, sprite2):
        try:
            return sprite1.collider.colliderect(sprite2.hit_box)
        except AttributeError:
            return False

    @staticmethod
    def collide_by_collider_in_radius(sprite1, sprite2):
        try:
            rect = sprite2.collider
            circle_center = pygame.Vector2(sprite1.collider.center)
            circle_radius = sprite1.radius

            closest_x = max(rect.left, min(circle_center[0], rect.right))
            closest_y = max(rect.top, min(circle_center[1], rect.bottom))

            closest_point = pygame.math.Vector2(closest_x, closest_y)

            distance_squared = circle_center.distance_squared_to(closest_point)

            return distance_squared < (circle_radius * circle_radius)
        except AttributeError:
            return False

    @staticmethod
    def collide_radius(sprite1, sprite2):
        dx = sprite1.rect.centerx - sprite2.rect.centerx
        dy = sprite1.rect.centery - sprite2.rect.centery

        distance_sq = dx ** 2 + dy ** 2

        sum_radii_sq = (sprite1.radius + sprite2.radius) ** 2

        return distance_sq < sum_radii_sq

    @staticmethod
    def collide_target_radius(sprite1, radius_1, sprite2, radius_2):
        dx = sprite1.rect.centerx - sprite2.rect.centerx
        dy = sprite1.rect.centery - sprite2.rect.centery

        distance_sq = dx ** 2 + dy ** 2

        sum_radii_sq = (radius_1 + radius_2) ** 2

        return distance_sq < sum_radii_sq

    @staticmethod
    def get_collision_side(rect1: pygame.Rect, rect2: pygame.Rect) -> str | bool:
        if not rect1.colliderect(rect2):
            return False

        dy_top = abs(rect1.top - rect2.bottom)
        dy_bottom = abs(rect1.bottom - rect2.top)
        dx_left = abs(rect1.left - rect2.right)
        dx_right = abs(rect1.right - rect2.left)

        min_overlap = min(dy_top, dy_bottom, dx_left, dx_right)

        if min_overlap == dy_top:
            return "top"
        elif min_overlap == dy_bottom:
            return "bottom"
        elif min_overlap == dx_left:
            return "left"
        elif min_overlap == dx_right:
            return "right"

        return False

    def __init__(self, pos, image, layer, size, collider_pos=(0, 0), collider_size=(0, 0), tag="default", parent=0, active=True, rot=0):
        super().__init__()

        if image:
            self.image = rescale_image(image, w=size[0], h=size[1]).convert_alpha()
        else:
            self.image = rescale_image(GameObject.EMPTY, w=size[0], h=size[1]).convert_alpha()

        self.pos = pygame.Vector2(pos)
        self.rot = rot
        self.size = size
        self.is_rotated = False
        self.radius = 0
        self._layer = layer
        self.active = active

        self.parent = parent
        if self.parent != 0:
            self.parent.children.append(self)

        self.children = []

        self.tag = tag

        self.rect = self.image.get_rect()
        self.rect.center = (self.get_pose() - CAMERA.get_global_pos()) * GLOBAL_SCALE * UNIT_SCALE + PLAYER_START_POS

        if collider_size != (0, 0):
            self.collider_pos = pygame.Vector2(collider_pos)
            self.collider = pygame.Rect(0, 0, collider_size[0] * GLOBAL_SCALE * UNIT_SCALE, collider_size[1] * GLOBAL_SCALE * UNIT_SCALE)
            self.collider.center = (self.get_pose() + self.collider_pos - CAMERA.get_global_pos()) * GLOBAL_SCALE * UNIT_SCALE + PLAYER_START_POS
        else:
            self.collider = 0

        self.components = []
        LAYERS["Game"].add(self)
        GAME_OBJECTS.add(self)
        ALL_OBJECTS.add(self)

    def update(self):
        for _com in self.components:
            _com.update()

        if self.rot != 0 and not self.is_rotated:
            self.image = pygame.transform.rotate(self.image, self.rot)
            old_center = self.rect.center
            self.rect = self.image.get_rect()
            self.rect.center = old_center
            self.is_rotated = True

        self.rect.center = (self.get_pose() - CAMERA.get_global_pos()) * GLOBAL_SCALE * UNIT_SCALE + PLAYER_START_POS
        if self.collider:
            self.collider.center = (self.get_pose() + self.collider_pos - CAMERA.get_global_pos()) * GLOBAL_SCALE * UNIT_SCALE + PLAYER_START_POS
        if HIT_BOXES:
            pygame.draw.rect(LAYERS["Hit_boxes"], (255, 255, 0), self.rect, 5)
            if self.collider:
                pygame.draw.rect(LAYERS["Hit_boxes"], (0, 255, 0), self.collider, 5)
            if self.radius > 0:
                pygame.draw.circle(LAYERS["Hit_boxes"], (255, 100, 0), self.rect.center, self.radius, 5)

    def get_pose(self):
        pos = (0, 0)
        if self.parent != 0:
            pos = self.parent.get_pose()
        return pygame.Vector2(self.pos[0] + pos[0], self.pos[1] + pos[1])

    def edit(self, image):
        self.image = image
        self.is_rotated = False

    def set_active(self, active):
        self.active = active


class InvisibleObject(pygame.sprite.Sprite):
    def __init__(self, pos, w, h, tag="default"):
        if w == 0 or h == 0:
            error("InvisibleObject: error - scale 0")

        self.tag = tag
        self.pos = pos
        self.w = w
        self.h = h
        self.collider = pygame.Rect(0, 0, w * GLOBAL_SCALE * UNIT_SCALE, h * GLOBAL_SCALE * UNIT_SCALE)
        self.collider.center = (self.pos - CAMERA.get_global_pos()) * GLOBAL_SCALE * UNIT_SCALE + PLAYER_START_POS
        super().__init__()
        OBSTACLES.add(self)
        ALL_OBJECTS.add(self)

    def update(self):
        self.collider.center = (self.pos - CAMERA.get_global_pos()) * GLOBAL_SCALE * UNIT_SCALE + PLAYER_START_POS
        if HIT_BOXES:
            pygame.draw.rect(LAYERS["Hit_boxes"], (255, 0, 0), self.collider, 5)


def rescale_image(image, cof=1, canvas=False, w=0, h=0):
    image_width, image_height = image.get_size()
    if w != 0:
        image_width = w
    if h != 0:
        image_height = h

    if not canvas:
        sprite = pygame.transform.scale(image, (int(image_width * UNIT_SCALE * GLOBAL_SCALE * cof)+1,
                                                     int(image_height * UNIT_SCALE * GLOBAL_SCALE * cof)+1))
    else:
        sprite = pygame.transform.scale(image, (int(image_width * GLOBAL_SCALE * cof),
                                                     int(image_height * GLOBAL_SCALE * cof)))
    sprite.set_colorkey((255, 0, 255))
    return sprite


def change_layer_of_object(_obj, layer):
    if layer == "Top":
        LAYERS["Game"].remove(_obj)
        LAYERS["Upper Game"].add(_obj)
    elif layer == "Game":
        LAYERS["Upper Game"].remove(_obj)
        LAYERS["Game"].add(_obj)


def create_flash_image(image, color=(255, 255, 255)):
    flashed_img = image.copy()

    mask = pygame.mask.from_surface(flashed_img)

    mask_surface = mask.to_surface(setcolor=color, unsetcolor=(255, 0, 255))
    mask_surface.set_colorkey((255, 0, 255))

    final_image = image.copy()
    final_image.fill((255, 0, 255))
    final_image.blit(mask_surface, (0, 0))
    final_image.set_colorkey((255, 0, 255))

    return final_image


def image_on_screen(pos):
    if -0.2 * WIDTH < pos.x < WIDTH * 1.1 and -0.2 * HEIGHT < pos.y < HEIGHT * 1.1:
        return True
    else:
        return False


def draw_cell(image, pos, layer="Background"):
    _pos = (int((pos.x-0.5) * GLOBAL_SCALE * UNIT_SCALE + PLAYER_START_POS.x),
            int((pos.y-0.5) * GLOBAL_SCALE * UNIT_SCALE + PLAYER_START_POS.y))
    if image_on_screen(pygame.Vector2(_pos)):
        LAYERS[layer].blit(image, _pos)


def error(text):
    print(text)
    pygame.quit()


def draw(screen):
    screen.blit(LAYERS["Background"], (0, 0))
    LAYERS["Game"].draw(screen)
    screen.blit(LAYERS["Top"], (0, 0))
    LAYERS["Upper Game"].draw(screen)
    if HIT_BOXES:
        screen.blit(LAYERS["Hit_boxes"], (0, 0))


def start():
    global GLOBAL_SCALE, PLAYER_START_POS, CAMERA
    GLOBAL_SCALE = HEIGHT/1080
    PLAYER_START_POS = pygame.Vector2(WIDTH/2, HEIGHT/2)
    LAYERS["Background"] = pygame.Surface((WIDTH, HEIGHT))
    LAYERS["Game"] = ActiveLayeredUpdates()
    LAYERS["Top"] = pygame.Surface((WIDTH, HEIGHT))
    LAYERS["Upper Game"] = ActiveLayeredUpdates()
    LAYERS["Hit_boxes"] = pygame.Surface((WIDTH, HEIGHT))
    CAMERA = Camera()


def update():
    ALL_OBJECTS.update()
