import Animator as Anim
import Items
import WoodenEngine
import InventoryManager
import MapGenerator
import math
import random
import collections

from pathfinding.core.grid import Grid
from pathfinding.finder.a_star import AStarFinder, DiagonalMovement
from enum import Enum

DIAGONAL_RATIO = math.tan(math.radians(22.5))

ENEMIES = WoodenEngine.pygame.sprite.Group()

HP_BAR_SIZE = (1, 1/256*32)
HP_BAR_RAM = 0


class DamageableObject(WoodenEngine.GameObject):
    class Direction(Enum):
        RIGHT = 0
        LEFT = 1

    def __init__(self, max_health, resistance, pos, image, layer, size, hit_box_size, hit_box_pos=(0, 0), collider_pos=(0, 0), collider_size=(0, 0), shadow_size=(0, 0), shadow_pos=(0, 0), tag="default", parent=0, active=True):
        super().__init__(pos, image, layer, size, collider_pos=collider_pos, collider_size=collider_size, tag=tag, parent=parent, active=active)
        self.max_health = max_health
        self.health = max_health
        self.hit_box_pos = WoodenEngine.pygame.Vector2(hit_box_pos)
        self.hit_box = WoodenEngine.pygame.Rect(0, 0, hit_box_size[0] * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE, hit_box_size[1] * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE)
        self.hit_box.center = (self.get_pose() + self.hit_box_pos - WoodenEngine.CAMERA.get_global_pos()) * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE + WoodenEngine.PLAYER_START_POS
        self.rb = WoodenEngine.RigidBody(self, resistance)

        self.time_of_hit = 0.25
        self.time = 0
        self.hit = False
        self.hit_color = (220, 0, 0)
        if shadow_size != (0, 0):
            self.shadow = WoodenEngine.GameObject(shadow_pos, WoodenEngine.GameObject.SHADOW, 0, shadow_size, parent=self)
        else:
            self.shadow = None

        self.direction = WoodenEngine.pygame.Vector2(0, 0)
        self.anim_direction = self.Direction.LEFT

    def kill(self):
        if self.shadow:
            self.shadow.kill()
        super().kill()

    def receive_damage(self, damage, _dir=(0, 0)):
        # Apply armor reduction if applicable
        defense = getattr(self, 'defense', 0)
        if defense > 0:
            # Flat reduction with a minimum of 1 damage
            damage = max(1, damage - defense)
            
        health = self.health - damage
        self.rb.set_force(_dir)
        if health < 0:
            self.health = 0
        else:
            self.health = health

    def heal(self, hp):
        health = self.health + hp
        if health > self.max_health:
            self.health = self.max_health
        else:
            self.health = health

    def update(self):
        super().update()
        self.hit_box.center = (self.get_pose() + self.hit_box_pos - WoodenEngine.CAMERA.get_global_pos()) * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE + WoodenEngine.PLAYER_START_POS
        if WoodenEngine.HIT_BOXES:
            WoodenEngine.pygame.draw.rect(WoodenEngine.LAYERS["Hit_boxes"], (0, 255, 255), self.hit_box, 5)
        self.process_hit()

    def process_hit(self):
        if self.hit:
            self.time += WoodenEngine.deltaTime
            if self.time >= self.time_of_hit:
                self.hit = False
                self.time = 0
            else:
                self.image = WoodenEngine.create_flash_image(self.image, self.hit_color)


class Enemy(DamageableObject):
    def __init__(self, max_health, resistance, pos, image, layer, size, hit_box_size, hit_box_pos=(0, 0), collider_pos=(0, 0), collider_size=(0, 0), shadow_size=(0, 0), shadow_pos=(0, 0),  hp_bar_pos=(0, -0.75), hp_bar_size=1.0, tag="default", parent=0, active=True, drop={}):
        super().__init__(max_health, resistance, pos, image, layer, size, hit_box_size, hit_box_pos, collider_pos=collider_pos, collider_size=collider_size, shadow_size=shadow_size, shadow_pos=shadow_pos, tag=tag, parent=parent, active=active)
        self.drop = drop
        self.health_bar = WoodenEngine.GameObject(hp_bar_pos, HP_BAR_RAM, 5, (HP_BAR_SIZE[0]*hp_bar_size, HP_BAR_SIZE[1]*hp_bar_size), parent=self, tag="hp")
        WoodenEngine.change_layer_of_object(self.health_bar, "Top")
        self.hp_bar_pos = hp_bar_pos
        self.HP_BAR_RAM = self.health_bar.image.copy()
        self.change_hp_level()

        self.radius = 5 * WoodenEngine.UNIT_SCALE * WoodenEngine.GLOBAL_SCALE
        self.speed = 1.5
        self.path = []

        self.player_attack = False
        self.target_node_index = 0

        self.can_move = True

    def receive_damage(self, damage, _dir=(0, 0)):
        super().receive_damage(damage, _dir)
        if self.health == 0:
            self.death()
        else:
            self.change_hp_level()
            self.hit = True

    def heal(self, hp):
        super().heal(hp)
        self.change_hp_level()

    def death(self):
        items = self.drop.keys()
        for item in items:
            amount = random.randint(self.drop[item][0], self.drop[item][1])
            if amount > 0:
                InventoryManager.DroppedItem(Items.get_item(item), amount, self.get_pose(), True)
        self.health_bar.kill()
        self.kill()

    def change_hp_level(self):
        surf = self.health_bar.image
        rect = surf.get_rect()
        surf.fill((255, 0, 255))
        WoodenEngine.pygame.draw.rect(surf, (0, 0, 0), (rect.height/32*5, rect.height/32*3, rect.width/256*246, rect.height/32*28))
        WoodenEngine.pygame.draw.rect(surf, (170, 0, 0), (rect.height/32*5, rect.height/32*3, rect.width/self.max_health*self.health/256*248, rect.height/32*28))
        surf.blit(self.HP_BAR_RAM, (0, 0))
        surf.set_colorkey((255, 0, 255))
        self.health_bar.edit(surf)

    def find_path(self, end_pos):
        try:
            end_pos = round(end_pos[0]), round(end_pos[1])
            grid = Grid(matrix=self.parent.grid_matrix)
            pos = self.parent.get_pos_in_grid(self.get_pose())
            start_node = grid.node(round(pos[0]), round(pos[1]))
            end_node = grid.node(end_pos[0], end_pos[1])

            finder = AStarFinder(diagonal_movement=DiagonalMovement.always)
            path, runs = finder.find_path(start_node, end_node, grid)
        except:
            return

        self.path = path
        self.target_node_index = 1

    def end_path(self):
        if len(self.path) > 0:
            self.path = []
            self.direction = WoodenEngine.pygame.math.Vector2(0, 0)
            self.rb.set_velocity(self.direction)

    def move(self):
        if not self.can_move:
            self.rb.set_velocity(WoodenEngine.pygame.Vector2(0, 0))
            return

        if not self.path:
            return

        if self.target_node_index >= len(self.path):
            self.end_path()
            return

        target_node = self.path[self.target_node_index]
        target_pos = WoodenEngine.pygame.math.Vector2(target_node.x, target_node.y)
        self.direction = (target_pos - self.parent.get_pos_in_grid(self.get_pose())).normalize()
        self.rb.set_velocity(self.direction * self.speed / (1 + int(not self.player_attack)))

        if self.parent.get_pos_in_grid(self.get_pose()).distance_squared_to(target_pos) < 0.1:
            self.target_node_index += 1

    def kill(self):
        self.health_bar.kill()
        super().kill()


class SmallSlime(Enemy):
    size = (1, 1)
    animation_folder = WoodenEngine.os.path.join(WoodenEngine.os.path.join(WoodenEngine.SPRITE_FOLDER, 'Creatures'), 'small_slime')
    animations = []

    def __init__(self, parent, pos):
        super().__init__(50, 20, pos, None, 2, SmallSlime.size, (0.6, 0.6), collider_size=(0.5, 0.5), shadow_size=(0.7, 1), shadow_pos=(0, -0.1), tag="Enemy", drop={"Slime": (2, 5), "Jelly": (-1, 2), "Slime Sword": (-8, 1)}, parent=parent)

        self.animator = Anim.Animator(self)

        self.chill_time = 1
        self.chill_timer = 0
        self.chill_walk_distance = 3

        self.last_target_grid_pos = None

        self.path_update_delay = 0.2
        self.path_timer = 0
        self.can_update_path = True

        self.hit_freq = 0.75
        self.hit_timer = 0
        self.can_hit = True

        self.is_spawned = False

        self.moveAnimID = 1
        self.set_anim()
        self.animator.play(self.animations[4])

    def update(self):
        if self.is_spawned:
            if WoodenEngine.GameObject.collide_radius(self, WoodenEngine.PLAYER):
                if not self.player_attack:
                    self.hit_timer = 0
                    self.can_hit = True

                    self.path_timer = 0
                    self.can_update_path = True

                    self.player_attack = True

                if not self.can_update_path:
                    self.path_timer += WoodenEngine.deltaTime
                    if self.path_timer >= self.path_update_delay:
                        self.path_timer = 0
                        self.can_update_path = True

                if not self.can_hit:
                    self.hit_timer += WoodenEngine.deltaTime
                    if self.hit_timer >= self.hit_freq:
                        self.hit_timer = 0
                        self.can_hit = True

                if self.can_update_path:
                    if 0.15 < self.get_pose().distance_squared_to(WoodenEngine.PLAYER.get_pose()) < 1:
                        self.direction = (WoodenEngine.PLAYER.get_pose() - self.get_pose()).normalize()
                        self.rb.set_velocity(self.direction * self.speed)
                    else:
                        target_grid_pos = self.parent.get_pos_in_grid(WoodenEngine.PLAYER.get_pos_for_enemy())

                        if target_grid_pos != self.last_target_grid_pos or not self.path:
                            self.find_path(target_grid_pos)
                            self.last_target_grid_pos = target_grid_pos
                            self.can_update_path = False
                        elif not self.path:
                            self.direction = WoodenEngine.pygame.math.Vector2(0, 0)
                            self.rb.set_velocity(self.direction)

                if WoodenEngine.GameObject.collide_by_hit_box(self, WoodenEngine.PLAYER):
                    if self.can_hit:
                        WoodenEngine.PLAYER.receive_damage(10)
                        self.can_hit = False
                        self.hit_timer = 0
            else:
                if self.player_attack:
                    self.end_path()
                    self.player_attack = False
                    self.chill_timer = 0

                if not self.path:
                    self.chill_timer += WoodenEngine.deltaTime
                    if self.chill_timer >= self.chill_time:
                        self.chill_timer = 0
                        self.find_path(self.parent.get_random_pos(self.get_pose(), self.chill_walk_distance))

            self.move()
            self.set_anim()
        super().update()

    def spawn(self):
        ENEMIES.add(self)
        self.is_spawned = True

    def set_anim(self):
        if self.direction.x < 0:
            self.anim_direction = self.Direction.LEFT
        elif self.direction.x > 0:
            self.anim_direction = self.Direction.RIGHT

        if self.direction.x == 0:
            if self.direction.y == 0:
                if self.anim_direction == self.Direction.LEFT:
                    self.moveAnimID = 1
                else:
                    self.moveAnimID = 2
            elif self.anim_direction == self.Direction.LEFT:
                self.moveAnimID = 0
            else:
                self.moveAnimID = 3
        elif self.anim_direction == self.Direction.LEFT:
            self.moveAnimID = 0
        else:
            self.moveAnimID = 3

        self.animator.play(self.animations[self.moveAnimID], 1 + int(self.player_attack) * 0.34)

    @staticmethod
    def load():
        SmallSlime.animations = [Anim.Animation(SmallSlime.animation_folder, 'small_slime_left_hop', 6, 0.6, SmallSlime.size),
                                 Anim.Animation(SmallSlime.animation_folder, 'small_slime_left_default_pose', 5, 1, SmallSlime.size),
                                 Anim.Animation(SmallSlime.animation_folder, 'small_slime_right_default_pose', 5, 1, SmallSlime.size),
                                 Anim.Animation(SmallSlime.animation_folder, 'small_slime_right_hop', 6, 0.6, SmallSlime.size),
                                 Anim.Animation(SmallSlime.animation_folder, 'small_slime_spawn', 24, 0.7, SmallSlime.size, flags={"end": (SmallSlime.spawn, "self")})]


class GigaSlime(Enemy):
    size = (3, 3)
    health = 200
    damage = 20
    jump_damage = 30
    amplitude = 3
    jump_time = 1
    force = 10

    animation_folder = WoodenEngine.os.path.join(WoodenEngine.os.path.join(WoodenEngine.SPRITE_FOLDER, 'Creatures'), 'giga_slime')
    animations = []

    def __init__(self, parent, pos):
        super().__init__(GigaSlime.health, 0, pos, None, 2, GigaSlime.size, (2.1, 2.1), collider_size=(2, 1), collider_pos=(0, 0.5), shadow_size=(2.5, 5), shadow_pos=(0, -1.1), hp_bar_pos=(0, -1.4), hp_bar_size=1.5, tag="Enemy", drop={"Slime": (5, 10), "Jelly": (2, 5), "Slime Sword": (-3, 1)}, parent=parent)
        self.body = WoodenEngine.GameObject((0, 0), None, 2, GigaSlime.size, parent=self)
        self.jump_zone = WoodenEngine.GameObject((0, 0), None, 2, GigaSlime.size, collider_size=(2.5, 1.6), collider_pos=(0, 0.6), parent=self)
        self.animator = Anim.Animator(self.body)

        self.radius = 0

        self.path_update_delay = 0.2
        self.path_timer = 0
        self.can_update_path = True

        self.hit_freq = 0.75
        self.hit_timer = 0
        self.can_hit = True

        self.jump_freq = 2.5
        self.jump_timer = 0
        self.can_jump = False

        self.in_air = False
        self.jump_is_started = False

        self.start_pos = pos
        self.end_pos = pos

        self.current_jump_time = 0

        self.is_spawned = False
        self.spawn()
        self.set_anim(self.body)

    def kill(self):
        self.body.kill()
        super().kill()

    def update(self):
        if self.is_spawned:
            if not self.player_attack:
                self.hit_timer = 0
                self.can_hit = True

                self.player_attack = True

            if not self.can_update_path:
                self.path_timer += WoodenEngine.deltaTime
                if self.path_timer >= self.path_update_delay:
                    self.path_timer = 0
                    self.can_update_path = True

            if not self.can_hit:
                self.hit_timer += WoodenEngine.deltaTime
                if self.hit_timer >= self.hit_freq:
                    self.hit_timer = 0
                    self.can_hit = True

            if not self.jump_is_started and not self.can_jump:
                self.jump_timer += WoodenEngine.deltaTime
                if self.jump_timer >= self.jump_freq:
                    self.jump_timer = 0
                    self.can_jump = True

            if not self.in_air:
                if WoodenEngine.GameObject.collide_by_hit_box(self, WoodenEngine.PLAYER):
                    if self.can_hit:
                        WoodenEngine.PLAYER.receive_damage(self.damage)
                        self.can_hit = False
                        self.hit_timer = 0

            if not self.jump_is_started and self.can_update_path and self.can_jump:
                self.jump()

        self.move()
        super().update()

    @staticmethod
    def set_anim(body):
        self = body.parent
        if not self.in_air:
            if self.anim_direction == self.Direction.LEFT:
                self.animator.play(self.animations[0])
            else:
                self.animator.play(self.animations[1])

    @staticmethod
    def set_animation_in_air(body):
        self = body.parent
        if self.anim_direction == self.Direction.LEFT:
            self.animator.play(self.animations[6])
        else:
            self.animator.play(self.animations[7])

    def set_animation_after_jump(self):
        if self.anim_direction == self.Direction.LEFT:
            self.animator.play(self.animations[2])
        else:
            self.animator.play(self.animations[3])

    def get_possible_end_pos(self):
        grid = self.parent.grid_matrix
        grid_height = len(grid)
        grid_width = len(grid[0])

        def is_valid_2x2_at(grid_pos):
            x, y = grid_pos
            if not (0 <= x < grid_width - 1 and 0 <= y < grid_height - 1):
                return False
            return (grid[y][x] == 1 and grid[y][x + 1] == 1 and
                    grid[y + 1][x] == 1 and grid[y + 1][x + 1] == 1)

        target_pos = self.parent.get_pos_in_grid(WoodenEngine.PLAYER.get_pose())
        start_grid_x = round(target_pos[0])
        start_grid_y = round(target_pos[1])

        if grid[start_grid_y][start_grid_x] == 0:
            target_pos = self.parent.get_pos_in_grid(WoodenEngine.PLAYER.get_pos_for_enemy())
            start_grid_x = round(target_pos[0])
            start_grid_y = round(target_pos[1])
            if grid[start_grid_y][start_grid_x] == 0:
                return self.get_pose()

        candidates = [
            (start_grid_x - 1, start_grid_y - 1),
            (start_grid_x, start_grid_y - 1),
            (start_grid_x - 1, start_grid_y),
            (start_grid_x, start_grid_y)
        ]

        validity_results = {c: is_valid_2x2_at(c) for c in candidates}

        if all(validity_results.values()):
            return WoodenEngine.PLAYER.get_pose() + (0, -0.5)

        else:
            available_candidates = [c for c, is_valid in validity_results.items() if is_valid]

            if not available_candidates:
                return self.get_pose()

            def get_distance_to_center(candidate_pos):
                center_x = candidate_pos[0] + 1
                center_y = candidate_pos[1] + 1
                return math.hypot(center_x - target_pos[0], center_y - target_pos[1])

            available_candidates.sort(key=get_distance_to_center)
            closest_candidate = available_candidates[0]

            return self.parent.get_pos_out_grid_in_room(WoodenEngine.pygame.Vector2(closest_candidate) + (0.5, 0)) + self.parent.get_pose()

    def jump(self):
        self.start_pos = self.get_pose()
        self.end_pos = self.get_possible_end_pos()
        if self.start_pos == self.end_pos:
            self.can_update_path = False
            return

        self.jump_is_started = True
        self.current_jump_time = 0
        self.can_jump = False
        if self.end_pos.x - self.start_pos.x < 0:
            self.anim_direction = self.Direction.LEFT
            self.animator.play(self.animations[4])
        else:
            self.anim_direction = self.Direction.RIGHT
            self.animator.play(self.animations[5])

    @staticmethod
    def do_jump(body):
        self = body.parent
        self.in_air = True
        WoodenEngine.change_layer_of_object(body, "Top")
        WoodenEngine.change_layer_of_object(self.shadow, "Top")

    def end_jump(self):
        self.jump_is_started = False
        self.in_air = False
        self.can_hit = False
        self.hit_timer = 0
        self.body.pos = (0, 0)
        self.health_bar.pos = self.hp_bar_pos
        WoodenEngine.CAMERA.start_shake(0.6, 0.4, 40)
        WoodenEngine.change_layer_of_object(self.body, "Game")
        WoodenEngine.change_layer_of_object(self.shadow, "Game")

        collisions = WoodenEngine.pygame.sprite.spritecollide(self.jump_zone, ENEMIES, False, WoodenEngine.GameObject.collide_by_hit_box)
        for enemy in collisions:
            if enemy != self:
                direction = enemy.get_pose() - self.get_pose()
                enemy.receive_damage(0, direction.normalize() * self.force)

        if WoodenEngine.GameObject.collide_by_hit_box(self.jump_zone, WoodenEngine.PLAYER):
            direction = WoodenEngine.PLAYER.get_pose() - self.get_pose()
            if direction[0] == 0 and direction[1] == 0:
                direction = WoodenEngine.pygame.Vector2(1, 0)
            WoodenEngine.PLAYER.receive_damage(self.jump_damage, direction.normalize() * self.force)

    def move(self):
        if self.in_air:
            start_pos = self.start_pos
            end_pos = self.end_pos
            amplitude = self.amplitude
            total_time = self.jump_time

            self.current_jump_time += WoodenEngine.deltaTime
            current_time = self.current_jump_time

            distance = start_pos.distance_to(end_pos)

            if distance <= 0:
                self.end_jump()
                return

            if current_time >= total_time:
                self.end_jump()
                return

            progress = current_time / total_time

            if progress > 0.85:
                self.set_animation_after_jump()

            current_pos = start_pos + (end_pos - start_pos) * progress

            parabolic_offset = WoodenEngine.pygame.Vector2(0, 4 * amplitude * (progress * progress - progress))

            self.body.pos = parabolic_offset
            self.health_bar.pos = self.hp_bar_pos + parabolic_offset
            self.pos = current_pos - self.parent.get_pose()

    def receive_damage(self, damage, _dir=(0, 0)):
        if not self.in_air and self.is_spawned:
            DamageableObject.receive_damage(self, damage)
            if self.health == 0:
                self.is_spawned = False
                if self.anim_direction == self.Direction.LEFT:
                    self.animator.play(self.animations[8])
                else:
                    self.animator.play(self.animations[9])
            else:
                self.change_hp_level()
                self.hit = True

    @staticmethod
    def spawn_small_slimes(body):
        WoodenEngine.CAMERA.start_shake(0.5, 0.6, 50)
        self = body.parent
        for y in range(2):
            for x in range(2):
                slime = spawn_creature("small_slime", self.parent, self.pos + (x - 0.5, y - 0.5))
                self.parent.enemies_group.add(slime)
                slime.rb.set_force(WoodenEngine.pygame.Vector2(-1 + x * 2, -1 + y * 2).normalize() * self.force)
        pass

    @staticmethod
    def end_explosion(body):
        body.parent.death()

    def spawn(self):
        ENEMIES.add(self)
        self.is_spawned = True

    @staticmethod
    def load():
        GigaSlime.animations = [Anim.Animation(GigaSlime.animation_folder, 'big_slime_dancing_left', 4, 0.8, GigaSlime.size),
                                Anim.Animation(GigaSlime.animation_folder, 'big_slime_dancing_right', 4, 0.8, GigaSlime.size),
                                Anim.Animation(GigaSlime.animation_folder, 'big_slime_grounded_left', 9, 0.7, GigaSlime.size, flags={"end": (GigaSlime.set_anim, "self")}),
                                Anim.Animation(GigaSlime.animation_folder, 'big_slime_grounded_right', 9, 0.7, GigaSlime.size, flags={"end": (GigaSlime.set_anim, "self")}),
                                Anim.Animation(GigaSlime.animation_folder, 'big_slime_hop_left', 9, 1, GigaSlime.size, flags={4: (GigaSlime.do_jump, "self"), "end": (GigaSlime.set_animation_in_air, "self")}),
                                Anim.Animation(GigaSlime.animation_folder, 'big_slime_hop_right', 9, 1, GigaSlime.size, flags={4: (GigaSlime.do_jump, "self"), "end": (GigaSlime.set_animation_in_air, "self")}),
                                Anim.StaticAnimation(GigaSlime.animation_folder, 'big_slime_in_air_left', GigaSlime.size),
                                Anim.StaticAnimation(GigaSlime.animation_folder, 'big_slime_in_air_right', GigaSlime.size),
                                Anim.Animation(GigaSlime.animation_folder, 'left_explosion', 19, 0.4, GigaSlime.size, flags={11: (GigaSlime.spawn_small_slimes, "self"), "end": (GigaSlime.end_explosion, "self")}),
                                Anim.Animation(GigaSlime.animation_folder, 'right_explosion', 19, 0.4, GigaSlime.size, flags={11: (GigaSlime.spawn_small_slimes, "self"), "end": (GigaSlime.end_explosion, "self")})]


class RoseBush(Enemy):
    class SpikeInAir(WoodenEngine.GameObject):
        damage = 10
        size = (0.6, 0.6)
        SPIKE_SPRITE = None

        def __init__(self, pos, _dir, room):
            super().__init__(pos, RoseBush.SpikeInAir.SPIKE_SPRITE, 3, RoseBush.SpikeInAir.size, collider_size=(0.5, 0.5), tag="bullet", parent=room)
            self.rb = WoodenEngine.RigidBody(self)
            self.rb.set_velocity(_dir)
            self.rot = math.degrees(math.atan2(-_dir[1], _dir[0]))

            self.start_pos = WoodenEngine.pygame.Vector2(pos)

        def update(self):
            super().update()
            if self.collider.colliderect(WoodenEngine.PLAYER.hit_box):
                WoodenEngine.PLAYER.receive_damage(RoseBush.SpikeInAir.damage)
                self.kill()
                return
            elif len(self.rb.coll_sides):
                self.kill()

        @staticmethod
        def load():
            RoseBush.SpikeInAir.SPIKE_SPRITE = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(WoodenEngine.os.path.join(RoseBush.animation_folder, "spike.png")), w=RoseBush.SpikeInAir.size[0], h=RoseBush.SpikeInAir.size[1])

    size = (1, 1)
    animation_folder = WoodenEngine.os.path.join(WoodenEngine.os.path.join(WoodenEngine.SPRITE_FOLDER, 'Creatures'), 'rose_bush')
    animations = []

    spike_speed = 6

    safe_dist = 4

    damage = 10

    spike_directions = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]

    def __init__(self, parent, pos):
        super().__init__(30, 25, pos, None, 2, RoseBush.size, (0.8, 0.6), collider_size=(0.7, 0.5), shadow_size=(1, 1.1), shadow_pos=(0, 0), tag="Enemy", drop={"Rose": (0, 2)}, parent=parent)

        self.animator = Anim.Animator(self)

        self.chill_time = 3
        self.chill_timer = 0
        self.chill_walk_distance = 7

        self.speed = 1

        self.last_target_grid_pos = None

        self.path_update_delay = 0.1
        self.path_timer = 0
        self.can_update_path = True

        self.hit_freq = 0.5
        self.hit_timer = 0
        self.can_hit = True

        self.spike_freq = 3
        self.spike_timer = 0
        self.can_spike = True

        self.moveAnimID = 1
        self.set_anim()

        self.radius = self.safe_dist * WoodenEngine.UNIT_SCALE * WoodenEngine.GLOBAL_SCALE
        self.can_move = True

        ENEMIES.add(self)

    def update(self):
        if self.can_update_path:
            self.can_update_path = False
            if WoodenEngine.GameObject.collide_radius(self, WoodenEngine.PLAYER):
                self.player_attack = True
            else:
                self.player_attack = False

        if not self.can_update_path:
            self.path_timer += WoodenEngine.deltaTime
            if self.path_timer >= self.path_update_delay:
                self.path_timer = 0
                self.can_update_path = True

        if not self.can_hit:
            self.hit_timer += WoodenEngine.deltaTime
            if self.hit_timer >= self.hit_freq:
                self.hit_timer = 0
                self.can_hit = True

        if not self.can_spike:
            self.spike_timer += WoodenEngine.deltaTime
            if self.spike_timer >= self.spike_freq:
                self.spike_timer = 0
                self.can_spike = True

        if not self.path:
            self.chill_timer += WoodenEngine.deltaTime
            if self.chill_timer >= self.chill_time:
                self.chill_timer = 0
                self.find_path(self.parent.get_random_pos(self.get_pose(), self.chill_walk_distance))

        if self.player_attack and self.can_spike:
            self.start_spikking()
            self.can_spike = False
            self.spike_timer = 0

        if self.player_attack and WoodenEngine.GameObject.collide_by_hit_box(self, WoodenEngine.PLAYER):
            if self.can_hit:
                WoodenEngine.PLAYER.receive_damage(self.damage)
                self.can_hit = False
                self.hit_timer = 0

        self.move()
        self.set_anim()
        super().update()

    def start_spikking(self):
        self.can_move = False
        if self.anim_direction == self.Direction.LEFT:
            self.animator.play(RoseBush.animations[4])
        else:
            self.animator.play(RoseBush.animations[5])

    def spit_spike(self):
        pos = self.pos.copy()
        for _dir in self.spike_directions:
            _dir = WoodenEngine.pygame.Vector2(_dir)
            RoseBush.SpikeInAir(pos + _dir * 0.6, _dir.normalize() * RoseBush.spike_speed, self.parent)

        self.can_move = True
        self.set_anim()

    def set_anim(self):
        if self.can_move:
            if self.direction.x < 0:
                self.anim_direction = self.Direction.LEFT
            elif self.direction.x > 0:
                self.anim_direction = self.Direction.RIGHT

            if self.direction.x == 0:
                if self.direction.y == 0:
                    if self.anim_direction == self.Direction.LEFT:
                        self.moveAnimID = 1
                    else:
                        self.moveAnimID = 2
                elif self.anim_direction == self.Direction.LEFT:
                    self.moveAnimID = 0
                else:
                    self.moveAnimID = 3
            elif self.anim_direction == self.Direction.LEFT:
                self.moveAnimID = 0
            else:
                self.moveAnimID = 3

            self.animator.play(self.animations[self.moveAnimID])

    def move(self):
        if not self.can_move:
            self.rb.set_velocity(WoodenEngine.pygame.Vector2(0, 0))
            return

        if not self.path:
            return

        if self.target_node_index >= len(self.path):
            self.end_path()
            return

        target_node = self.path[self.target_node_index]
        target_pos = WoodenEngine.pygame.math.Vector2(target_node.x, target_node.y)
        self.direction = (target_pos - self.parent.get_pos_in_grid(self.get_pose())).normalize()
        self.rb.set_velocity(self.direction * self.speed)

        if self.parent.get_pos_in_grid(self.get_pose()).distance_squared_to(target_pos) < 0.1:
            self.target_node_index += 1

    @staticmethod
    def load():
        RoseBush.animations = [Anim.Animation(RoseBush.animation_folder, 'rose_bush_walk_left', 5, 0.75, RoseBush.size),
                             Anim.StaticAnimation(RoseBush.animation_folder, 'rose_bush_left', RoseBush.size),
                             Anim.StaticAnimation(RoseBush.animation_folder, 'rose_bush_right', RoseBush.size),
                             Anim.Animation(RoseBush.animation_folder, 'rose_bush_walk_right', 5, 0.75, RoseBush.size),
                             Anim.Animation(RoseBush.animation_folder, 'spike_rose_bush_left', 6, 1, RoseBush.size, flags={"end": (RoseBush.spit_spike, "self")}),
                             Anim.Animation(RoseBush.animation_folder, 'spike_rose_bush_right', 6, 1, RoseBush.size, flags={"end": (RoseBush.spit_spike, "self")})]
        RoseBush.SpikeInAir.load()


class Spider(Enemy):
    class Web(DamageableObject):
        WEB_SPRITE = None
        size = (0.8, 0.8)
        FORCE = 0.3
        HEALTH = 2

        def __init__(self, pos, room):
            super().__init__(self.HEALTH, 0, pos, self.WEB_SPRITE, 1, self.size, self.size, parent=room)
            self.components.remove(self.rb)
            self.rb = None
            self.hit_color = (20, 20, 20)
            self.time_of_hit = 0.2

            ENEMIES.add(self)

        def update(self):
            super().update()
            if self.hit_box.colliderect(WoodenEngine.PLAYER.collider):
                WoodenEngine.PLAYER.slow(Spider.Web.FORCE)

        def receive_damage(self, damage, _dir=(0, 0)):
            health = self.health - 1
            if health <= 0:
                self.kill()
            else:
                self.rb.set_force(_dir)
                self.health = health
                self.hit = True

        def process_hit(self):
            if self.hit:
                self.time += WoodenEngine.deltaTime
                if self.time >= self.time_of_hit:
                    self.hit = False
                    self.time = 0
                    self.image = Spider.Web.WEB_SPRITE
                else:
                    self.image = WoodenEngine.create_flash_image(self.image, self.hit_color)

        @staticmethod
        def load():
            Spider.Web.WEB_SPRITE = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(WoodenEngine.os.path.join(Spider.animation_folder, "web.png")), w=Spider.Web.size[0], h=Spider.Web.size[1])

    class ToxicInAir(WoodenEngine.GameObject):
        toxic_damage = 15
        size = (1.5, 1.5)
        animations = []

        def __init__(self, pos, _dir, dis, room):
            super().__init__(pos, None, 3, Spider.ToxicInAir.size, collider_size=(0.5, 0.5), tag="bullet", parent=room)
            self.rb = WoodenEngine.RigidBody(self)
            self.animator = Anim.Animator(self)
            self.animator.play(Spider.ToxicInAir.animations[0])
            self.rb.set_velocity(_dir)
            self.rot = math.degrees(math.atan2(-_dir[1], _dir[0]))

            self.start_pos = WoodenEngine.pygame.Vector2(pos)
            self.dis = dis

        def end_start(self):
            self.animator.play(Spider.ToxicInAir.animations[1])

        def update(self):
            super().update()
            if self.collider.colliderect(WoodenEngine.PLAYER.hit_box):
                WoodenEngine.PLAYER.receive_damage(Spider.ToxicInAir.toxic_damage)
                self.kill()
                return

            if self.start_pos.distance_squared_to(self.pos) >= self.dis**2:
                Spider.ToxicOnFlour(self.pos, self.parent)
                self.kill()
            elif len(self.rb.coll_sides):
                sides = self.rb.coll_sides
                if "top" in sides:
                    Spider.ToxicOnFlour((self.pos[0], round(self.pos[1]) - 0.25), self.parent, "top")
                    self.kill()
                elif "right" in sides:
                    Spider.ToxicOnFlour((round(self.pos[0]) - 0.25, self.pos[1]), self.parent, "right")
                    self.kill()
                elif "bottom" in sides:
                    Spider.ToxicOnFlour((self.pos[0], round(self.pos[1]) - 0.25), self.parent, "bottom")
                    self.kill()
                elif "left" in sides:
                    Spider.ToxicOnFlour((round(self.pos[0]) + 0.25, self.pos[1]), self.parent, "left")
                    self.kill()

        @staticmethod
        def load():
            Spider.ToxicInAir.animations = [Anim.Animation(Spider.animation_folder, 'kislota_start', 3, 0.3, Spider.ToxicInAir.size, flags={"end": (Spider.ToxicInAir.end_start, "self")}),
                                            Anim.Animation(Spider.animation_folder, 'kislota', 8, 0.5, Spider.ToxicInAir.size)]

    class ToxicOnFlour(WoodenEngine.GameObject):
        size = (1.5, 1.5)
        animations = []

        toxic_damage = 5
        hit_time = 0.5

        life_time = 10

        def __init__(self, pos, room, side=None):
            if not side:
                layer = 1
            else:
                layer = 3

            super().__init__(pos, None, layer, Spider.ToxicOnFlour.size, collider_size=(1, 0.5), tag="bullet", parent=room)
            self.animator = Anim.Animator(self)
            self.luzha = False

            if not side:
                self.animator.play(Spider.ToxicOnFlour.animations[0])
            elif side == "top":
                self.animator.play(Spider.ToxicOnFlour.animations[3])
            elif side == "right":
                self.animator.play(Spider.ToxicOnFlour.animations[4])
            elif side == "bottom":
                self.animator.play(Spider.ToxicOnFlour.animations[5])
            elif side == "left":
                self.animator.play(Spider.ToxicOnFlour.animations[6])

            self.life_timer = Spider.ToxicOnFlour.life_time
            self.hit_timer = 0

        def create_luzha(self):
            self.animator.play(Spider.ToxicOnFlour.animations[1])
            self.luzha = True

        def update(self):
            super().update()
            if self.luzha:
                self.life_timer -= WoodenEngine.deltaTime
                if self.life_timer <= 0:
                    self.animator.play(Spider.ToxicOnFlour.animations[2])
                    self.luzha = False

                if self.hit_timer > 0:
                    self.hit_timer -= WoodenEngine.deltaTime
                    if self.hit_timer < 0:
                        self.hit_timer = 0

                if self.hit_timer == 0 and WoodenEngine.GameObject.collide_by_collider(self, WoodenEngine.PLAYER):
                    WoodenEngine.PLAYER.receive_damage(Spider.ToxicOnFlour.toxic_damage)
                    self.hit_timer = Spider.ToxicOnFlour.hit_time

        @staticmethod
        def load():
            Spider.ToxicOnFlour.animations = [
                Anim.Animation(Spider.animation_folder, 'appearing_of_luzha', 9, 0.2, Spider.ToxicOnFlour.size, flags={"end": (Spider.ToxicOnFlour.create_luzha, "self")}),
                Anim.StaticAnimation(Spider.animation_folder, 'luzha', Spider.ToxicOnFlour.size),
                Anim.Animation(Spider.animation_folder, 'disappearing_of_luzha', 9, 0.2, Spider.ToxicOnFlour.size, flags={"end": (Spider.ToxicOnFlour.kill, "self")}),
                Anim.Animation(Spider.animation_folder, 'kislota_top', 8, 0.6, Spider.ToxicOnFlour.size, flags={"end": (Spider.ToxicOnFlour.kill, "self")}),
                Anim.Animation(Spider.animation_folder, 'kislota_right_wall', 8, 0.6, Spider.ToxicOnFlour.size, flags={"end": (Spider.ToxicOnFlour.kill, "self")}),
                Anim.Animation(Spider.animation_folder, 'kislota_bottom', 8, 0.6, Spider.ToxicOnFlour.size, flags={"end": (Spider.ToxicOnFlour.kill, "self")}),
                Anim.Animation(Spider.animation_folder, 'kislota_left_wall', 8, 0.6, Spider.ToxicOnFlour.size, flags={"end": (Spider.ToxicOnFlour.kill, "self")})]

    class SpiderState(Enum):
        CHILL = 0
        GO_TO_SAFE = 1
        SAFE_ATTACK = 2

    size = (1, 1)
    animation_folder = WoodenEngine.os.path.join(WoodenEngine.os.path.join(WoodenEngine.SPRITE_FOLDER, 'Creatures'), 'spider')
    animations = []

    toxic_speed = 7
    toxic_gap_dis = 1

    safe_dist = 5

    damage = 10

    def __init__(self, parent, pos):
        super().__init__(30, 25, pos, None, 2, Spider.size, (0.8, 0.6), collider_size=(0.7, 0.5), shadow_size=(1, 1.1), shadow_pos=(0, 0), tag="Enemy", drop={"Spider Fang": (-1, 2), "Spider Eye": (-1, 1)}, parent=parent)

        self.animator = Anim.Animator(self)

        self.chill_time = 2
        self.chill_timer = 0
        self.chill_walk_distance = 4

        self.speed = 2.8

        self.last_target_grid_pos = None

        self.path_update_delay = 0.1
        self.path_timer = 0
        self.can_update_path = True

        self.hit_freq = 0.5
        self.hit_timer = 0
        self.can_hit = True

        self.spit_freq = 3
        self.spit_timer = 0
        self.can_spit = True

        self.web_timer = 0
        self.can_web = True

        self.moveAnimID = 1
        self.set_anim()

        self.radius = 7 * WoodenEngine.UNIT_SCALE * WoodenEngine.GLOBAL_SCALE
        self.state = self.SpiderState.CHILL

        ENEMIES.add(self)

    def update(self):
        if WoodenEngine.GameObject.collide_radius(self, WoodenEngine.PLAYER):
            if not self.player_attack:
                self.hit_timer = 0
                self.can_hit = True

                self.path_timer = 0
                self.can_update_path = True

                self.player_attack = True
                self.end_path()

            if not self.can_update_path:
                self.path_timer += WoodenEngine.deltaTime
                if self.path_timer >= self.path_update_delay:
                    self.path_timer = 0
                    self.can_update_path = True

            if not self.can_hit:
                self.hit_timer += WoodenEngine.deltaTime
                if self.hit_timer >= self.hit_freq:
                    self.hit_timer = 0
                    self.can_hit = True

            if not self.can_spit:
                self.spit_timer += WoodenEngine.deltaTime
                if self.spit_timer >= self.spit_freq:
                    self.spit_timer = 0
                    self.can_spit = True

            if not self.can_web:
                self.web_timer += WoodenEngine.deltaTime
                if self.web_timer >= self.web_freq:
                    self.web_timer = 0
                    self.can_web = True

            _dist = self.get_pose().distance_squared_to(WoodenEngine.PLAYER.get_pose())
            if _dist < (self.safe_dist-1)**2:
                self.state = self.SpiderState.GO_TO_SAFE
                if self.can_update_path:
                    target_grid_pos = self.safe_pos(WoodenEngine.PLAYER.get_pos_for_enemy())

                    if target_grid_pos != self.last_target_grid_pos or not self.path:
                        self.find_path(target_grid_pos)
                        self.last_target_grid_pos = target_grid_pos
                        self.can_update_path = False
            elif not self.path:
                self.state = self.SpiderState.SAFE_ATTACK

            if self.can_move and self.can_web and self.state == self.SpiderState.GO_TO_SAFE and 2 < _dist < (self.safe_dist - 2) ** 2:
                self.start_create_web()
                self.can_web = False
                self.web_timer = 0

            if self.state != self.SpiderState.SAFE_ATTACK and WoodenEngine.GameObject.collide_by_hit_box(self, WoodenEngine.PLAYER):
                if self.can_hit:
                    WoodenEngine.PLAYER.receive_damage(self.damage)
                    self.can_hit = False
                    self.hit_timer = 0

            if self.can_move and self.state == self.SpiderState.SAFE_ATTACK and self.can_spit:
                self.start_spitting()
                self.can_spit = False
                self.spit_timer = 0

        else:
            if self.player_attack:
                self.end_path()
                self.player_attack = False
                self.chill_timer = 0
                self.state = self.SpiderState.CHILL

            if not self.path:
                self.chill_timer += WoodenEngine.deltaTime
                if self.chill_timer >= self.chill_time:
                    self.chill_timer = 0
                    self.find_path(self.parent.get_random_pos(self.get_pose(), self.chill_walk_distance))

        self.move()
        self.set_anim()
        super().update()

    def safe_pos(self, reference_pos):
        grid = self.parent.grid_matrix

        pos = self.parent.get_pos_in_grid(self.get_pose())
        start_pos = (round(pos[0]), round(pos[1]))

        pos = self.parent.get_pos_in_grid(reference_pos)
        reference_pos = (round(pos[0]), round(pos[1]))

        min_distance = self.safe_dist

        grid_height = len(grid)
        grid_width = len(grid[0])

        queue = collections.deque([start_pos])
        visited = {start_pos}

        directions = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]

        while queue:
            current_x, current_y = queue.popleft()

            for dx, dy in directions:
                next_x, next_y = current_x + dx, current_y + dy
                neighbor = (next_x, next_y)

                if neighbor in visited:
                    continue

                if not (0 <= next_x < grid_width and 0 <= next_y < grid_height):
                    continue

                if grid[next_y][next_x] == 0:
                    continue

                visited.add(neighbor)

                distance_to_ref = math.hypot(next_x - reference_pos[0], next_y - reference_pos[1])

                if distance_to_ref >= min_distance:
                    return neighbor

                queue.append(neighbor)

        return None

    def start_spitting(self):
        if self.get_pose()[0] > WoodenEngine.PLAYER.get_pose()[0]:
            self.anim_direction = self.Direction.LEFT
            self.can_move = False
            self.animator.play(Spider.animations[4])
        else:
            self.anim_direction = self.Direction.RIGHT
            self.can_move = False
            self.animator.play(Spider.animations[5])

    def start_create_web(self):
        if self.anim_direction == self.Direction.LEFT:
            self.can_move = False
            self.animator.play(Spider.animations[6])
        else:
            self.can_move = False
            self.animator.play(Spider.animations[7])

    def spit_toxic(self):
        pos = self.pos.copy()
        if self.anim_direction == self.Direction.LEFT:
            pos -= WoodenEngine.pygame.Vector2(self.size[0], 0) * 0.4
        else:
            pos += WoodenEngine.pygame.Vector2(self.size[0], 0) * 0.4
        _dir = WoodenEngine.pygame.Vector2(WoodenEngine.PLAYER.get_pose() - self.parent.get_pose() - self.pos)
        Spider.ToxicInAir(pos, _dir.normalize() * Spider.toxic_speed, _dir.length() + Spider.toxic_gap_dis, self.parent)

    def go_move(self):
        self.can_move = True
        self.set_anim()

    def create_web(self):
        Spider.Web(self.pos, self.parent)
        self.can_move = True
        self.set_anim()

    def set_anim(self):
        if self.can_move:
            if self.direction.x < 0:
                self.anim_direction = self.Direction.LEFT
            elif self.direction.x > 0:
                self.anim_direction = self.Direction.RIGHT

            if self.direction.x == 0:
                if self.direction.y == 0:
                    if self.anim_direction == self.Direction.LEFT:
                        self.moveAnimID = 1
                    else:
                        self.moveAnimID = 2
                elif self.anim_direction == self.Direction.LEFT:
                    self.moveAnimID = 0
                else:
                    self.moveAnimID = 3
            elif self.anim_direction == self.Direction.LEFT:
                self.moveAnimID = 0
            else:
                self.moveAnimID = 3

            self.animator.play(self.animations[self.moveAnimID], 1 + int(self.player_attack) * 0.5)

    @staticmethod
    def load():
        Spider.animations = [Anim.Animation(Spider.animation_folder, 'spider_walk_left', 6, 0.5, Spider.size),
                             Anim.Animation(Spider.animation_folder, 'spider_left', 5, 1, Spider.size),
                             Anim.Animation(Spider.animation_folder, 'spider_right', 5, 1, Spider.size),
                             Anim.Animation(Spider.animation_folder, 'spider_walk_right', 6, 0.5, Spider.size),
                             Anim.Animation(Spider.animation_folder, 'toxic_spider_left', 13, 0.4, Spider.size, flags={3: (Spider.spit_toxic, "self"), "end": (Spider.go_move, "self")}),
                             Anim.Animation(Spider.animation_folder, 'toxic_spider_right', 13, 0.4, Spider.size, flags={3: (Spider.spit_toxic, "self"), "end": (Spider.go_move, "self")}),
                             Anim.Animation(Spider.animation_folder, 'web_spider_left', 7, 0.25, Spider.size, flags={"end": (Spider.create_web, "self")}),
                             Anim.Animation(Spider.animation_folder, 'web_spider_right', 7, 0.25, Spider.size, flags={"end": (Spider.create_web, "self")})]
        Spider.Web.load()
        Spider.ToxicInAir.load()
        Spider.ToxicOnFlour.load()


class Player(DamageableObject):
    INDICATOR = WoodenEngine.pygame.image.load(WoodenEngine.os.path.join(WoodenEngine.SPRITE_FOLDER, "indicator.png"))
    CHESTPLATE_SPRITES = {}

    @staticmethod
    def load_chestplate_sprites():
        folder = WoodenEngine.os.path.join(WoodenEngine.SPRITE_FOLDER, 'Chestplates')
        for ct_name in ('iron', 'gold', 'diamond'):
            anim = Anim.Animation(folder, ct_name, 6, 0.5, (1, 1))
            Player.CHESTPLATE_SPRITES[ct_name] = anim.sprites

    def __init__(self, pos):
        super().__init__(100, 20, pos, None, 3, (1, 1), (0.4, 0.8), collider_pos=(0, 0.45), collider_size=(0.6, 0.3), shadow_size=(0.6, 0.6), shadow_pos=(0, 0.275), tag="Player")
        ENEMIES.remove(self)
        self.indicator = WoodenEngine.GameObject((0, 0.2), self.INDICATOR, 0, self.size, parent=self)
        WoodenEngine.change_layer_of_object(self.indicator, "Top")
        self.radius = 0.5 * WoodenEngine.UNIT_SCALE * WoodenEngine.GLOBAL_SCALE

        self.animator = Anim.Animator(self)

        self.speed = 4

        self.animation_folder = WoodenEngine.os.path.join(WoodenEngine.SPRITE_FOLDER, 'PlayerAnimations')
        self.animations = [Anim.Animation(self.animation_folder, 'LeftRun', 6, 0.5, self.size),
                           Anim.Animation(self.animation_folder, 'PlayerDefaultPoseLeft', 8, 1.6, self.size),
                           Anim.Animation(self.animation_folder, 'PlayerDefaultPoseRight', 8, 1.6, self.size),
                           Anim.Animation(self.animation_folder, 'RightRun', 6, 0.5, self.size)]
        self.moveAnimID = 1

        self.sword_hits = [WoodenEngine.GameObject((0, -1), None, self.layer, (1.5, 1.5), collider_pos=(0, 0.5), collider_size=(1.4, 1), parent=self, active=False),
                           WoodenEngine.GameObject((1, 0), None, self.layer, (1.5, 1.5), collider_pos=(-0.5, 0), collider_size=(1, 1.4), parent=self, active=False),
                           WoodenEngine.GameObject((0, 1), None, self.layer, (1.5, 1.5), collider_pos=(0, -0.5), collider_size=(1.4, 1), parent=self, active=False),
                           WoodenEngine.GameObject((-1, 0), None, self.layer, (1.5, 1.5), collider_pos=(0.5, 0), collider_size=(1, 1.4), parent=self, active=False)]
        self.sword_animators = [Anim.Animator(self.sword_hits[0]),
                                Anim.Animator(self.sword_hits[1]),
                                Anim.Animator(self.sword_hits[2]),
                                Anim.Animator(self.sword_hits[3])]
        self.sword_animations = [Anim.Animation(self.animation_folder, 'UpperHit', 11, 0.2, self.sword_hits[0].size, flags={5: (Player.sword_hit, self), "end": (Player.end_sword_hit, (self))}),
                                 Anim.Animation(self.animation_folder, 'RightHit', 11, 0.2, self.sword_hits[1].size, flags={5: (Player.sword_hit, self), "end": (Player.end_sword_hit, (self))}),
                                 Anim.Animation(self.animation_folder, 'LowerHit', 11, 0.2, self.sword_hits[2].size, flags={5: (Player.sword_hit, self), "end": (Player.end_sword_hit, (self))}),
                                 Anim.Animation(self.animation_folder, 'LeftHit', 11, 0.2, self.sword_hits[3].size, flags={5: (Player.sword_hit, self), "end": (Player.end_sword_hit, (self))})]
        self.sword_hit_direction = -1

        # Armor system
        self.defense = 0
        self.equipped_armor = {"helmet": None, "chestplate": None}

        # Armor overlays
        self.chestplate_type = None
        self.chestplate_overlay = WoodenEngine.GameObject((0, 0), None, 4, self.size, parent=self)
        self.chestplate_overlay.set_active(False)
        
        self.helmet_type = None
        self.helmet_overlay = WoodenEngine.GameObject((0, 0), None, 5, self.size, parent=self)
        self.helmet_overlay.set_active(False)

        WoodenEngine.GAME_OBJECTS.remove(self)
        WoodenEngine.ALL_OBJECTS.remove(self)

        WoodenEngine.PLAYER = self
        WoodenEngine.CAMERA.set_target(self)
        InventoryManager.create_interface()

        self.slow_cof = 1

        # Final defense recalc after interface is ready
        self.recalculate_defense()

    def update(self):
        self.move()
        self.set_anim()
        super().update()

        # Chestplate sync rendering
        if self.chestplate_type and self.chestplate_overlay.active:
            is_running = self.moveAnimID in (0, 3)
            # Match current frame of base animation
            if is_running:
                frame_idx = self.animator.frames % 6
            else:
                # Default pose (idle)
                frame_idx = 0
                
            sprite_list = self.CHESTPLATE_SPRITES.get(self.chestplate_type)
            if sprite_list and frame_idx < len(sprite_list):
                sprite = sprite_list[frame_idx].copy()
                # Flip overlay if player is facing right
                if self.moveAnimID in (2, 3):
                    sprite = WoodenEngine.pygame.transform.flip(sprite, True, False)
                self.chestplate_overlay.edit(sprite)

        if WoodenEngine.click_keys.get("E", False):
            self.do_interaction()

        target_item = InventoryManager.get_target_hot_slot_item()
        if WoodenEngine.click_keys.get("MOUSE_LEFT", False):
            if target_item and target_item.type == "melee_weapon":
                self.do_sword_hit(WoodenEngine.click_keys.get("MOUSE_LEFT", False), target_item)
        elif WoodenEngine.click_keys.get("MOUSE_RIGHT", False):
            if target_item and target_item.type == "consumable":
                InventoryManager.consume_item_from_arm(self)
            elif target_item and target_item.type == "armor":
                self.equip_armor(target_item)

    def get_pos_for_enemy(self):
        return self.get_pose() - self.collider_pos

    def slow(self, cof):
        self.slow_cof = cof

    def move(self):
        direction_x, direction_y = (0, 0)
        keys = WoodenEngine.pressed_keys
        if keys[WoodenEngine.pygame.K_w]:
            direction_y = -1
        elif keys[WoodenEngine.pygame.K_s]:
            direction_y = 1

        if keys[WoodenEngine.pygame.K_d]:
            direction_x = 1
        elif keys[WoodenEngine.pygame.K_a]:
            direction_x = -1

        self.direction.x, self.direction.y = direction_x, direction_y
        self.rb.set_velocity((direction_x * self.speed * self.slow_cof, direction_y * self.speed * self.slow_cof))

        self.animator.speed = self.slow_cof
        self.slow_cof = 1

    def set_anim(self):
        if self.direction.x == 0:
            if self.direction.y == 0:
                if self.moveAnimID != 1 and self.moveAnimID != 2:
                    if self.moveAnimID == 3:
                        self.moveAnimID = 2
                    else:
                        self.moveAnimID = 1
            elif self.moveAnimID == 1:
                self.moveAnimID = 0
            elif self.moveAnimID == 2:
                self.moveAnimID = 3
        elif self.direction.x < 0:
            self.moveAnimID = 0
        else:
            self.moveAnimID = 3

        self.animator.play(self.animations[self.moveAnimID])

    def do_sword_hit(self, pos, weapon):
        InventoryManager.can_change_hot_slot = False
        player_vec = WoodenEngine.pygame.Vector2(WoodenEngine.PLAYER.rect.center)
        target_vec = pos

        direction_vector = target_vec - player_vec

        if direction_vector.x == 0 and direction_vector.y == 0:
            direction = 0
        else:
            if abs(direction_vector.x) > abs(direction_vector.y):
                if direction_vector.x > 0:
                    direction = 1
                else:
                    direction = 3
            else:
                if direction_vector.y > 0:
                    direction = 2
                else:
                    direction = 0

        if self.sword_hit_direction == -1:
            self.sword_hit_direction = direction
            self.sword_animators[direction].play(self.sword_animations[direction], weapon.speed_of_attack)
            self.sword_hits[direction].set_active(True)

    def sword_hit(self):
        target_item = InventoryManager.get_target_hot_slot_item()
        collisions = WoodenEngine.pygame.sprite.spritecollide(self.sword_hits[self.sword_hit_direction], ENEMIES, False, WoodenEngine.GameObject.collide_by_hit_box)
        for enemy in collisions:
            direction = enemy.get_pose() - self.get_pose()
            enemy.receive_damage(target_item.damage, direction.normalize() * target_item.force)

    def end_sword_hit(self):
        self.sword_hits[self.sword_hit_direction].set_active(False)
        self.sword_animators[self.sword_hit_direction].reset()
        self.sword_hit_direction = -1
        InventoryManager.can_change_hot_slot = True

    def equip_armor(self, armor_item):
        self.equipped_armor[armor_item.armor_type] = armor_item
        self.recalculate_defense()
        
        if armor_item.armor_type == "chestplate":
            self.equip_chestplate(armor_item.name)
        elif armor_item.armor_type == "helmet":
            self.equip_helmet(armor_item.name)

    def recalculate_defense(self):
        self.defense = sum(item.defense for item in self.equipped_armor.values() if item)
        if InventoryManager.INTERFACE:
            InventoryManager.INTERFACE.update_armor_display(self.defense)

    def equip_chestplate(self, item_name):
        ct_key = item_name.lower().split()[0]
        if ct_key in self.CHESTPLATE_SPRITES:
            self.chestplate_type = ct_key
            self.chestplate_overlay.set_active(True)

    def unequip_chestplate(self):
        self.chestplate_type = None
        self.chestplate_overlay.set_active(False)
        self.equipped_armor["chestplate"] = None
        self.recalculate_defense()
        
    def equip_helmet(self, item_name):
        # Trigger bald sprite swap
        self.animator.set_suffix("_bald")
        self.helmet_type = item_name.lower().split()[0]
        self.helmet_overlay.set_active(True)
        # Force current animation to reload with suffix
        self.set_anim()

    def unequip_helmet(self):
        self.animator.set_suffix("")
        self.helmet_type = None
        self.helmet_overlay.set_active(False)
        self.equipped_armor["helmet"] = None
        self.recalculate_defense()
        self.set_anim()

    def receive_damage(self, damage, _dir=(0, 0)):
        super().receive_damage(damage, _dir)
        if self.health == 0:
            self.death()
        else:
            InventoryManager.INTERFACE.change_hp_level(self.health, self.max_health)
            WoodenEngine.CAMERA.start_shake(0.4, 0.1, 50)
            self.hit = True

    def death(self):
        InventoryManager.clear_inventory()
        MapGenerator.go_to_start_floor()
        self.health = self.max_health
        InventoryManager.INTERFACE.change_hp_level(self.health, self.max_health)
        InventoryManager.push_start_inventory()

    def heal(self, hp):
        super().heal(hp)
        InventoryManager.INTERFACE.change_hp_level(self.health, self.max_health)

    def do_interaction(self):
        collisions = WoodenEngine.pygame.sprite.spritecollide(self, WoodenEngine.GAME_OBJECTS, False, WoodenEngine.GameObject.collide_by_collider_in_radius)
        for col in collisions:
            if col.tag == "exit":
                col.exit()
                break
            elif col.tag == "home":
                col.home()
                break


def spawn_creature(name, parent, pos):
    if name == "small_slime":
        return SmallSlime(parent, pos)
    elif name == "rose_bush":
        return RoseBush(parent, pos)
    elif name == "giga_slime":
        return GigaSlime(parent, pos + (0.5, 0.5))
    elif name == "spider":
        return Spider(parent, pos)


def get_mod_size(name):
    if name == "giga_slime":
        return 2
    else:
        return 1


def start():
    SmallSlime.load()
    GigaSlime.load()
    RoseBush.load()
    Spider.load()
    Player.load_chestplate_sprites()
    global HP_BAR_RAM
    HP_BAR_RAM = WoodenEngine.pygame.image.load(WoodenEngine.os.path.join(InventoryManager.InventoryMenu.INVENTORY_SPRITE_FOLDER, f"hp_bar_ram_3.png"))
    player = Player(WoodenEngine.pygame.Vector2(0, 0))
