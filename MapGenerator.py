<<<<<<< HEAD
import InventoryManager
=======
>>>>>>> a7a2e3f38d5d99f929158bb25ff115d48f1725a3
import WoodenEngine
import os
import math
import random
import collections
import string
import Animator as Anim
import Creatures as Cr
import noise
<<<<<<< HEAD
=======
import InventoryManager
>>>>>>> a7a2e3f38d5d99f929158bb25ff115d48f1725a3

ROOM_CREATOR = []
MIN_PLAYER_DISTANCE = 4
MIN_MOB_DISTANCE = 3

room_sprites = []
rooms = WoodenEngine.pygame.sprite.Group()
hallways = WoodenEngine.pygame.sprite.Group()

rooms_and_hallways_bounds = []

start_room_prefab = {'width': 5, 'height': 5}
end_room_prefab = {'width': 5, 'height': 5}

room_prefabs = [[{'width': 7, 'height': 7, "enemies": ["rose_bush"]}],
                [{'width': 11, 'height': 11, "enemies": ["spider", "spider", "spider"], "horizontal_walls": [((2, 2), 3), ((2, 11), 3), ((8, 2), 3), ((8, 11), 3)], "vertical_walls": [((2, 2), 3), ((2, 9), 2), ((10, 2), 3), ((10, 9), 2)]}]]

SEED = 0

dungeon_flour = -1

END_ROOM = 0


class GreenRoomCreator:
    GREEN_ROOM_FOLDER = os.path.join(os.path.join(WoodenEngine.SPRITE_FOLDER, 'Rooms'), 'GreenRoom')

    def __init__(self):
        self.flours = [[WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "green_flour_0.png")), w=1, h=1).convert_alpha(),
                        WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "green_flour_0_with_plant_0.png")), w=1, h=1).convert_alpha(),
                        WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "green_flour_0_with_plant_1.png")), w=1, h=1).convert_alpha(),
                        WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "green_flour_0_with_plant_2.png")), w=1, h=1).convert_alpha()]]
        self.walls = [WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "green_wall_0.png")), w=1, h=1).convert_alpha(),
                      [WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "green_wall_1.png")), w=1, h=1).convert_alpha(),
                       WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "green_wall_1_with_leafs_0.png")), w=1, h=1).convert_alpha(),
                       WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "green_wall_1_with_leafs_1.png")), w=1, h=1).convert_alpha()],
                      WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "green_wall_2.png")), w=1, h=1).convert_alpha(),
                      WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "green_wall_3.png")), w=1, h=1).convert_alpha(),
                      WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "green_wall_middle.png")), w=1, h=1).convert_alpha(),
                      WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "green_wall_4.png")), w=1, h=1).convert_alpha(),
                      WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "green_wall_5.png")), w=1, h=1).convert_alpha(),
                      WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "green_wall_6.png")), w=1, h=1).convert_alpha()]
        self.decor = [WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "leafs_on_wall_0.png")), w=1, h=1).convert_alpha(),
                      WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "leafs_on_wall_1.png")), w=1, h=1).convert_alpha(),
                      WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "leafs_on_wall_2.png")), w=1, h=1).convert_alpha(),
                      WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "leafs_on_wall_3.png")), w=1, h=1).convert_alpha()]

        self.stairs = WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "green_stairs.png"))
        self.home_door = WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "green_door.png"))

        folder = os.path.join(os.path.join(self.GREEN_ROOM_FOLDER, "Animations"), "GreenDoor")
        vertical_folder = os.path.join(folder, "Vertical")
        horizontal_folder = os.path.join(folder, "Horizontal")
        self.horizontal_door_animations = [Anim.Animation(horizontal_folder, 'open_green_door', 11, 0.25, (3, 2), flags={"end": (Doors.set_open_state, "self")}),
                                           Anim.Animation(horizontal_folder, 'close_green_door', 11, 0.25, (3, 2), flags={"end": (Doors.set_close_state, "self")}),
                                           Anim.StaticAnimation(horizontal_folder, 'open_state_of_green_door', (3, 2)),
                                           Anim.StaticAnimation(horizontal_folder, 'close_state_of_green_door', (3, 2))]

        self.vertical_door_animations = [Anim.Animation(vertical_folder, 'open_green_door', 11, 0.25, (1, 4), flags={"end": (Doors.set_open_state, "self")}),
                                         Anim.Animation(vertical_folder, 'close_green_door', 11, 0.25, (1, 4), flags={"end": (Doors.set_close_state, "self")}),
                                         Anim.StaticAnimation(vertical_folder, 'open_state_of_green_door', (1, 4)),
                                         Anim.StaticAnimation(vertical_folder, 'close_state_of_green_door', (1, 4))]

        self.door_backgrounds = [WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "green_door_background_vertical.png")),
                                 WoodenEngine.pygame.image.load(os.path.join(self.GREEN_ROOM_FOLDER, "green_door_background_horizontal.png"))]

    def get_cell_image(self, cell_type, pos, _random):
        if cell_type == 0:
            return None
        elif cell_type == 1:
            if _random:
                return MapCell.get_random_cell(pos, self.flours[0], 1.75, 0.45)
            else:
                return self.flours[0][0]
        elif cell_type <= 9:
            if cell_type == MapCell.MapCellType.WALL:
                if _random:
                    return MapCell.get_random_cell(pos, self.walls[1], 3, 0.2)
                else:
                    return self.walls[1][0]
            return self.walls[cell_type-2]
        else:
            return self.decor[cell_type-10]


class GreyRoomCreator:
    GREY_ROOM_FOLDER = os.path.join(os.path.join(WoodenEngine.SPRITE_FOLDER, 'Rooms'), 'GreyRoom')

    def __init__(self):
        self.flours = [[WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "grey_floor_0.png")), w=1, h=1).convert_alpha(),
                        WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "grey_floor_0_with_cracks_0.png")), w=1, h=1).convert_alpha(),
                        WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "grey_floor_0_with_cracks_1.png")), w=1, h=1).convert_alpha()]]
        self.walls = [WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "roots.png")), w=1, h=1).convert_alpha(),
                      [WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "grey_wall_1.png")), w=1, h=1).convert_alpha(),
                       WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "grey_wall_with_cracks_0.png")), w=1, h=1).convert_alpha(),
                       WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "grey_wall_with_cracks_1.png")), w=1, h=1).convert_alpha()],
                      WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "grey_wall_2.png")), w=1, h=1).convert_alpha(),
                      WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "grey_wall_3.png")), w=1, h=1).convert_alpha(),
                      WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "grey_wall_middle.png")), w=1, h=1).convert_alpha(),
                      WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "grey_wall_4.png")), w=1, h=1).convert_alpha(),
                      WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "grey_wall_5.png")), w=1, h=1).convert_alpha(),
                      WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "grey_wall_6.png")), w=1, h=1).convert_alpha()]
        self.decor = [WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "top_roots.png")), w=1, h=1).convert_alpha(),
                      WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "right_side_roots.png")), w=1, h=1).convert_alpha(),
                      WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "bottom_roots.png")), w=1, h=1).convert_alpha(),
                      WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "left_side_roots.png")), w=1, h=1).convert_alpha()]

        self.stairs = WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "grey_stairs.png"))
        self.home_door = WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "grey_door.png"))

        folder = os.path.join(os.path.join(self.GREY_ROOM_FOLDER, "Animations"), "GreyDoor")
        vertical_folder = os.path.join(folder, "Vertical")
        horizontal_folder = os.path.join(folder, "Horizontal")
        self.horizontal_door_animations = [Anim.Animation(horizontal_folder, 'open_grey_door', 11, 0.25, (3, 2), flags={"end": (Doors.set_open_state, "self")}),
                                           Anim.Animation(horizontal_folder, 'close_grey_door', 11, 0.25, (3, 2), flags={"end": (Doors.set_close_state, "self")}),
                                           Anim.StaticAnimation(horizontal_folder, 'open_state_of_grey_door', (3, 2)),
                                           Anim.StaticAnimation(horizontal_folder, 'close_state_of_grey_door', (3, 2))]

        self.vertical_door_animations = [Anim.Animation(vertical_folder, 'open_grey_door', 11, 0.25, (1, 4), flags={"end": (Doors.set_open_state, "self")}),
                                         Anim.Animation(vertical_folder, 'close_grey_door', 11, 0.25, (1, 4), flags={"end": (Doors.set_close_state, "self")}),
                                         Anim.StaticAnimation(vertical_folder, 'open_state_of_grey_door', (1, 4)),
                                         Anim.StaticAnimation(vertical_folder, 'close_state_of_grey_door', (1, 4))]

        self.door_backgrounds = [WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "grey_door_background_vertical.png")),
                                 WoodenEngine.pygame.image.load(os.path.join(self.GREY_ROOM_FOLDER, "grey_door_background_horizontal.png"))]

    def get_cell_image(self, cell_type, pos, _random):
        if cell_type == 0:
            return None
        elif cell_type == 1:
            if _random:
                return MapCell.get_random_cell(pos, self.flours[0], 1.75, 0.45)
            else:
                return self.flours[0][0]
        elif cell_type <= 9:
            if cell_type == MapCell.MapCellType.WALL:
                if _random:
                    return MapCell.get_random_cell(pos, self.walls[1], 3, 0.2)
                else:
                    return self.walls[1][0]
            return self.walls[cell_type-2]
        else:
            return self.decor[cell_type-10]


class MapCell:
    @staticmethod
    def get_random_cell(pos, cells, freq, chance):
        random_generator = random.Random()
        random_generator.seed(SEED)

        base = int(random_generator.uniform(-100, 100))
        value = noise.pnoise2(pos[0] / freq, pos[1] / freq, base=base)

        if value > chance:
            num = random.randrange(1, len(cells))
            return cells[int(num)]
        else:
            return cells[0]

    class MapCellType:
        NONE = 0
        FLOUR = 1
        LOWER_WALL = 7
        RIGHT_LOWER_WALL = 9
        LEFT_LOWER_WALL = 8
        WALL = 3
        RIGHT_WALL = 5
        LEFT_WALL = 4
        MIDDLE_WALL = 6

        UPPER_WALL = 2
        UPPER_UPPER = 10
        RIGHT_UPPER = 11
        LOWER_UPPER = 12
        LEFT_UPPER = 13

    class Cell:
        def __init__(self, map_cell, cell_type, layer, _random=True):
            self.image = ROOM_CREATOR[map_cell.room_type].get_cell_image(cell_type, map_cell.get_pose(), _random)
            self.map_cell = map_cell
            self.layer = layer
            self.cell_type = cell_type

        def edit(self, cell_type, _random=True):
            self.image = ROOM_CREATOR[self.map_cell.room_type].get_cell_image(cell_type, self.map_cell.get_pose(), _random)

    def __init__(self, room, pos, _random=True):
        self.room_type = room.room_type
        self.room = room
        self.pos = WoodenEngine.pygame.Vector2(pos)
        self.cells = []
        self.random = _random

    def get_pose(self):
        pos = self.room.get_pose()
        return WoodenEngine.pygame.Vector2(self.pos[0] + pos[0], self.pos[1] + pos[1])

    def set_type(self, cell_type):
        if cell_type == MapCell.MapCellType.UPPER_WALL:
            self.cells.clear()
            self.cells.append(self.Cell(self, cell_type, "Top", self.random))
            return

        if cell_type in [1, 6, 8, 7, 3, 5, 4]:
            layer = "Background"
        else:
            layer = "Top"

        for cell in self.cells:
            if cell.cell_type == cell_type:
                return
            if cell.cell_type == MapCell.MapCellType.UPPER_WALL:
                return
            if layer == "Background" and cell.layer == "Background":
                if cell.cell_type == MapCell.MapCellType.MIDDLE_WALL or cell_type == MapCell.MapCellType.WALL:
                    cell.edit(cell_type, self.random)
                    return

        self.cells.append(self.Cell(self, cell_type, layer, self.random))

    def update(self, room_pos, room_w, room_h):
        for cell in self.cells:
            WoodenEngine.draw_cell(cell.image, self.pos - (room_w/2+0.5, room_h/2+0.5) + room_pos - WoodenEngine.CAMERA.get_global_pos(), cell.layer)

    @staticmethod
    def set_cell_type(cells, y, x, cell_type):
        if x < len(cells[0]) and y < len(cells):
            return cells[y][x].set_type(cell_type)


class WallCreator:
    class Mod:
        WITHOUT_END = 1
        LEFT = 2
        MIDDLE = 3
        RIGHT = 4

    def __init__(self, pos, w, h, room_type):
        self.pos = WoodenEngine.pygame.Vector2(pos)
        self.room_type = room_type
        self.walls = []
        self.cells = [[MapCell(self, (j, i), not (j == 1 or j == w or i == 1 or i == h)) for j in range(w + 2)] for i in range(h + 2)]
        self._w_of_creator = w
        self._h_of_creator = h
        for y in range(h):
            for x in range(w):
                self.cells[y+1][x+1].set_type(MapCell.MapCellType.FLOUR)

    def get_pose(self):
        return self.pos

    def set_wall_cell(self, y, x):
        pass

    def generate_horizontal_wall(self, start_pos, length, is_lower_room_wal=False, mods=[]):
        for x in range(start_pos[0] + 1, start_pos[0] + length + 1):
            MapCell.set_cell_type(self.cells, start_pos[1] + 1, x, MapCell.MapCellType.UPPER_WALL)

        for x in range(start_pos[0], start_pos[0] + length):
            MapCell.set_cell_type(self.cells, start_pos[1], x + 1, MapCell.MapCellType.UPPER_UPPER)
        for x in range(start_pos[0], start_pos[0] + length):
            MapCell.set_cell_type(self.cells, start_pos[1] + 2, x + 1, MapCell.MapCellType.LOWER_UPPER)
        if not (self.Mod.WITHOUT_END in mods):
            MapCell.set_cell_type(self.cells, start_pos[1] + 1, start_pos[0], MapCell.MapCellType.LEFT_UPPER)
            MapCell.set_cell_type(self.cells, start_pos[1] + 1, start_pos[0] + length + 1, MapCell.MapCellType.RIGHT_UPPER)

        if self.Mod.LEFT in mods or self.Mod.MIDDLE in mods:
            MapCell.set_cell_type(self.cells, start_pos[1] + 2, start_pos[0]+1, MapCell.MapCellType.LEFT_WALL)
            self.set_wall_cell(start_pos[1] - 1, start_pos[0] - 1)
        else:
            MapCell.set_cell_type(self.cells, start_pos[1] + 2, start_pos[0] + 1, MapCell.MapCellType.WALL)
            self.set_wall_cell(start_pos[1] - 1, start_pos[0] - 1)
        for x in range(start_pos[0]+2, start_pos[0] + length):
            MapCell.set_cell_type(self.cells, start_pos[1]+2, x, MapCell.MapCellType.WALL)
            self.set_wall_cell(start_pos[1] - 1, x - 2)
        if self.Mod.RIGHT in mods or self.Mod.MIDDLE in mods:
            MapCell.set_cell_type(self.cells, start_pos[1] + 2, start_pos[0] + length, MapCell.MapCellType.RIGHT_WALL)
            self.set_wall_cell(start_pos[1] - 1, start_pos[0] + length - 2)
        else:
            MapCell.set_cell_type(self.cells, start_pos[1] + 2, start_pos[0] + length, MapCell.MapCellType.WALL)
            self.set_wall_cell(start_pos[1] - 1, start_pos[0] + length - 2)

        if is_lower_room_wal:
            self.walls.append(WoodenEngine.InvisibleObject(self.get_pose() - (self._w_of_creator/2, self._h_of_creator/2) + start_pos + (length/2, 2.5), length, 2, "wall"))
            if self.Mod.LEFT in mods or self.Mod.MIDDLE in mods:
                MapCell.set_cell_type(self.cells, start_pos[1] + 3, start_pos[0]+1, MapCell.MapCellType.LEFT_LOWER_WALL)
            else:
                MapCell.set_cell_type(self.cells, start_pos[1] + 3, start_pos[0] + 1, MapCell.MapCellType.LOWER_WALL)
            for x in range(start_pos[0] + 2, start_pos[0] + length):
                MapCell.set_cell_type(self.cells, start_pos[1] + 3, x, MapCell.MapCellType.LOWER_WALL)
            if self.Mod.RIGHT in mods or self.Mod.MIDDLE in mods:
                MapCell.set_cell_type(self.cells, start_pos[1] + 3, start_pos[0] + length, MapCell.MapCellType.RIGHT_LOWER_WALL)
            else:
                MapCell.set_cell_type(self.cells, start_pos[1] + 3, start_pos[0] + length, MapCell.MapCellType.LOWER_WALL)
        else:
            self.walls.append(WoodenEngine.InvisibleObject(self.get_pose() - (self._w_of_creator/2, self._h_of_creator/2) + start_pos + (length/2, 2), length, 1, "wall"))

    def generate_vertical_wall(self, start_pos, length, mods=[]):
        self.walls.append(WoodenEngine.InvisibleObject(self.get_pose() - (self._w_of_creator / 2, self._h_of_creator / 2) + start_pos + (0.5, length / 2 + 1.5), 1, length, "wall"))

        for y in range(start_pos[1], start_pos[1] + length):
            MapCell.set_cell_type(self.cells, y + 1, start_pos[0] + 1, MapCell.MapCellType.UPPER_WALL)
            if y > start_pos[1]:
                self.set_wall_cell(y - 2, start_pos[0] - 1)

        if self.Mod.LEFT in mods:
            MapCell.set_cell_type(self.cells, start_pos[1] + length + 1, start_pos[0] + 1, MapCell.MapCellType.LEFT_WALL)
        elif self.Mod.RIGHT in mods:
            MapCell.set_cell_type(self.cells, start_pos[1] + length + 1, start_pos[0] + 1, MapCell.MapCellType.RIGHT_WALL)
        elif self.Mod.MIDDLE in mods:
            MapCell.set_cell_type(self.cells, start_pos[1] + length + 1, start_pos[0] + 1, MapCell.MapCellType.MIDDLE_WALL)
        else:
            MapCell.set_cell_type(self.cells, start_pos[1] + length + 1, start_pos[0] + 1, MapCell.MapCellType.WALL)

        self.set_wall_cell(start_pos[1] + length - 2, start_pos[0] - 1)

        for y in range(start_pos[1], start_pos[1] + length):
            MapCell.set_cell_type(self.cells, y + 1, start_pos[0], MapCell.MapCellType.LEFT_UPPER)
        for y in range(start_pos[1], start_pos[1] + length):
            MapCell.set_cell_type(self.cells, y + 1, start_pos[0] + 2, MapCell.MapCellType.RIGHT_UPPER)
        if not (self.Mod.WITHOUT_END in mods):
            MapCell.set_cell_type(self.cells, start_pos[1] + length + 1, start_pos[0] + 1, MapCell.MapCellType.LOWER_UPPER)
            MapCell.set_cell_type(self.cells, start_pos[1], start_pos[0] + 1, MapCell.MapCellType.UPPER_UPPER)


class Room(WallCreator, WoodenEngine.pygame.sprite.Sprite):
    def __init__(self, w, h, pos, room_type, prefab):
        if w < 5 or h < 5 or w % 2 == 0 or h % 2 == 0:
            WoodenEngine.error("Room: error - min size of room 5x5 and w(h) = n*2+1 (5, 7, 9....)")
        WoodenEngine.pygame.sprite.Sprite.__init__(self)
        WallCreator.__init__(self, pos, w + 2, h + 5, room_type)
        self.w = w
        self.h = h
        self.exit_pos = {}
        self.doors = []
        self.rect = WoodenEngine.pygame.Rect(0, 0, (self.w+3) * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE, (self.h+5) * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE)
        self.rect.center = (self.pos - WoodenEngine.CAMERA.get_global_pos()) * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE + WoodenEngine.PLAYER_START_POS
        self.children = []
        self.safe_room = True
        self.prefab = prefab
        enemies = prefab.get("enemies", None)
        if enemies:
            self.safe_room = False
            self.enemies = enemies
            self.enemies_group = WoodenEngine.pygame.sprite.Group()

            self.closed = False
            self.zone_of_trap = WoodenEngine.pygame.Rect(0, 0, (self.w - 0.5) * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE, (self.h + 0.5) * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE)
            self.zone_of_trap.center = (self.pos + (0, 0.5) - WoodenEngine.CAMERA.get_global_pos()) * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE + WoodenEngine.PLAYER_START_POS

            self.grid_matrix = [[1 for j in range(w)] for i in range(h + 1)]

    def set_wall_cell(self, y, x):
        if not self.safe_room and y in range(len(self.grid_matrix)) and x in range(len(self.grid_matrix[0])):
            self.grid_matrix[y][x] = 0

    def kill(self):
        for wall in self.walls:
            wall.kill()
        super().kill()

    def open_doors(self):
        for door in self.doors:
            door.open()

    def close_doors(self):
        for door in self.doors:
            door.close()
        WoodenEngine.CAMERA.start_shake(0.4, 0.1, 50)
        self.generate_mobs()

    def get_pos_in_grid(self, pos_out_room):
        return WoodenEngine.pygame.Vector2((pos_out_room[0] - self.pos[0] + self.w//2, pos_out_room[1] - self.pos[1] + self.h//2))

    def get_pos_out_grid_in_room(self, pos_in_grid):
        return WoodenEngine.pygame.Vector2((pos_in_grid[0] - self.w//2, pos_in_grid[1] - self.h//2))

    def get_random_pos(self, start_pos, distance):
        pos = self.get_pos_in_grid(start_pos)
        ext_x = [int(pos[0] - distance), int(pos[0] + distance)]
        ext_y = [int(pos[1] - distance), int(pos[1] + distance)]

        if ext_x[0] < 0:
            ext_x[0] = 0
        if ext_y[0] < 0:
            ext_y[0] = 0

        if ext_x[1] >= len(self.grid_matrix[0]):
            ext_x[1] = len(self.grid_matrix[0]) - 1
        if ext_y[1] >= len(self.grid_matrix):
            ext_y[1] = len(self.grid_matrix) - 1

        return WoodenEngine.pygame.Vector2(random.randint(ext_x[0], ext_x[1]), random.randint(ext_y[0], ext_y[1]))

    def create_exit(self, code, pos):
        walls = ["upper", "right", "lower", "left"]
        if code in walls:
            self.exit_pos[code] = pos

    def create_room(self):
        if self.exit_pos.get("upper", "none") != "none":
            if not self.safe_room:
                self.doors.append(Doors((self.exit_pos["upper"], -1 - self.h / 2 + 0.35), self.room_type, 2, self, True))

            sizes = [(self.w+2)//2-1 + self.exit_pos["upper"], self.w - 1 - ((self.w+2)//2-1 + self.exit_pos["upper"])]
            self.generate_horizontal_wall((0, 0), sizes[0], mods=[WallCreator.Mod.RIGHT])
            self.generate_horizontal_wall((sizes[0] + 3, 0), sizes[1], mods=[WallCreator.Mod.LEFT])
        else:
            self.generate_horizontal_wall((0, 0), self.w + 2)

        if self.exit_pos.get("right", "none") != "none":
            if not self.safe_room:
                self.doors.append(Doors((1 + self.w // 2 - 0.35, self.exit_pos["right"] - 0.5), self.room_type, 2, self, False))

            sizes = [(self.h + 3) // 2 - 2 + self.exit_pos["right"], self.h - ((self.h + 3) // 2 - 1 + self.exit_pos["right"])]
            self.generate_vertical_wall((self.w+1, 0), sizes[0], mods=[WallCreator.Mod.LEFT])
            self.generate_vertical_wall((self.w+1, sizes[0] + 4), sizes[1], mods=[WallCreator.Mod.RIGHT])
        else:
            self.generate_vertical_wall((self.w+1, 0), self.h + 3, mods=[WallCreator.Mod.RIGHT])

        if self.exit_pos.get("lower", "none") != "none":
            if not self.safe_room:
                self.doors.append(Doors((self.exit_pos["lower"], 1 + self.h / 2 - 0.35), self.room_type, 4,  self, True))
                grid_pos = self.exit_pos["lower"] + self.w // 2 + 1

                for j in range(0, 3):
                    self.grid_matrix[self.h][grid_pos - j + 1] = 1

            sizes = [(self.w + 2) // 2 - 1 + self.exit_pos["lower"], self.w - 1 - ((self.w + 2) // 2 - 1 + self.exit_pos["lower"])]
            self.generate_horizontal_wall((0, self.h+2), sizes[0], True, mods=[WallCreator.Mod.LEFT])
            self.generate_horizontal_wall((sizes[0] + 3, self.h+2), sizes[1], True, mods=[WallCreator.Mod.RIGHT])

            self.generate_vertical_wall((sizes[0] - 1, self.h+2), 3)
            self.generate_vertical_wall((sizes[0] + 3, self.h+2), 3)
        else:
            self.generate_horizontal_wall((0, self.h+2), self.w + 2, True, mods=[WallCreator.Mod.MIDDLE])

        if self.exit_pos.get("left", "none") != "none":
            if not self.safe_room:
                self.doors.append(Doors((-self.w // 2 + 0.35, self.exit_pos["left"] - 0.5), self.room_type, 2, self, False))
            sizes = [(self.h + 3) // 2 - 2 + self.exit_pos["left"], self.h - ((self.h + 3) // 2 - 1 + self.exit_pos["left"])]
            self.generate_vertical_wall((0, 0), sizes[0], mods=[WallCreator.Mod.RIGHT])
            self.generate_vertical_wall((0, sizes[0] + 4), sizes[1], mods=[WallCreator.Mod.LEFT])

        else:
            self.generate_vertical_wall((0, 0), self.h + 3, mods=[WallCreator.Mod.LEFT])

        hor_walls = self.prefab.get("horizontal_walls", [])
        ver_walls = self.prefab.get("vertical_walls", [])

        for wall in hor_walls:
            self.generate_horizontal_wall(wall[0], wall[1], mods=[WallCreator.Mod.MIDDLE])

        for wall in ver_walls:
            self.generate_vertical_wall(wall[0], wall[1], mods=[WallCreator.Mod.MIDDLE])

    def generate_mobs(self):
        player_grid_pos = self.get_pos_in_grid(WoodenEngine.PLAYER.get_pose())
        mob_names = []
        for i in range(len(self.enemies)):
            mob_names.append((self.enemies[i], Cr.get_mod_size(self.enemies[i])))

        walkable_points = set()
        for x in range(len(self.grid_matrix[0])):
            for y in range(len(self.grid_matrix)):
                if self.grid_matrix[y][x] == 1:
                    walkable_points.add((x, y))

        if not walkable_points:
            return

        all_occupied_cells = set()
        final_placements = []

        def get_distance(pos1, pos2):
            return math.hypot(pos1[0] - pos2[0], pos1[1] - pos2[1])

        player_exclusion_zone = {p for p in walkable_points if get_distance(p, player_grid_pos) < MIN_PLAYER_DISTANCE}

        mob_names.sort(key=lambda item: item[1], reverse=True)

        for mob_name, mob_size in mob_names:

            candidate_positions = []
            if mob_size == 1:
                candidate_positions = list(walkable_points)
            elif mob_size == 2:
                for x in range(len(self.grid_matrix[0])):
                    for y in range(len(self.grid_matrix)):
                        pos = (x, y)
                        area_cells = {(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)}
                        if area_cells.issubset(walkable_points):
                            candidate_positions.append(pos)

            random.shuffle(candidate_positions)

            for pos in candidate_positions:
                new_mob_cells = set()
                if mob_size == 1:
                    new_mob_cells = {pos}
                elif mob_size == 2:
                    new_mob_cells = {(pos[0], pos[1]), (pos[0] + 1, pos[1]), (pos[0], pos[1] + 1),
                                     (pos[0] + 1, pos[1] + 1)}

                if new_mob_cells & player_exclusion_zone or new_mob_cells & all_occupied_cells:
                    continue

                is_far_enough = True
                if all_occupied_cells:
                    for new_cell in new_mob_cells:
                        for occupied_cell in all_occupied_cells:
                            if get_distance(new_cell, occupied_cell) < MIN_MOB_DISTANCE:
                                is_far_enough = False
                                break
                        if not is_far_enough:
                            break

                if not is_far_enough:
                    continue

                final_placements.append((mob_name, pos))
                all_occupied_cells.update(new_mob_cells)
                break

        for name, pos in final_placements:
            self.enemies_group.add(Cr.spawn_creature(name, self, self.get_pos_out_grid_in_room(pos)))

    def update(self):
        if not self.safe_room:
            if not self.closed:
                if self.zone_of_trap.colliderect(WoodenEngine.PLAYER.collider):
                    self.close_doors()
                    self.closed = True
                    WoodenEngine.CAMERA.set_target(self)
            elif len(self.enemies_group) == 0:
                self.closed = False
                self.safe_room = True
                self.zone_of_trap = 0
                WoodenEngine.CAMERA.set_target(WoodenEngine.PLAYER)
                self.open_doors()

        for cell_row in self.cells:
            for cell in cell_row:
                cell.update(self.pos, self.w+2, self.h+4)

        self.rect.center = (self.pos - WoodenEngine.CAMERA.get_global_pos()) * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE + WoodenEngine.PLAYER_START_POS

        if not self.safe_room:
            self.zone_of_trap.center = (self.pos + (0, 0.5) - WoodenEngine.CAMERA.get_global_pos()) * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE + WoodenEngine.PLAYER_START_POS

        if WoodenEngine.HIT_BOXES:
            WoodenEngine.pygame.draw.rect(WoodenEngine.LAYERS["Hit_boxes"], (0, 0, 255), self.rect, 10)
            if not self.safe_room:
                WoodenEngine.pygame.draw.rect(WoodenEngine.LAYERS["Hit_boxes"], (100, 100, 255), self.zone_of_trap, 10)


class Hallway(WallCreator, WoodenEngine.pygame.sprite.Sprite):
    def __init__(self, room_1, room_2, room_type, horizontal, pos):
        WoodenEngine.pygame.sprite.Sprite.__init__(self)
        self.room_type = room_type
        self.horizontal = horizontal

        if self.horizontal:
            room_1.create_exit("right", round(pos - room_1.pos.y))
            room_2.create_exit("left", round(pos - room_2.pos.y))
            self.w = int(abs(room_1.pos.x - room_2.pos.x) - ((room_1.w+1)/2 + 3 + (room_2.w+1)/2)) + 2
            self.h = 3
            pos = room_1.pos + ((room_1.w+2)/2 + self.w/2, round(pos - room_1.pos.y))
            WallCreator.__init__(self, pos, self.w, self.h + 5, room_type)

            self.rect = WoodenEngine.pygame.Rect(0, 0,
                                                 self.w * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE,
                                                 (self.h + 5) * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE)
            self.rect.center = (self.pos - WoodenEngine.CAMERA.get_global_pos()) * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE + WoodenEngine.PLAYER_START_POS

            self.generate_horizontal_wall((0, 0), self.w, mods=[WallCreator.Mod.WITHOUT_END])
            self.generate_horizontal_wall((0, self.h+2), self.w, True, mods=[WallCreator.Mod.WITHOUT_END])
        else:
            room_1.create_exit("upper", round(pos - room_1.pos.x))
            room_2.create_exit("lower", round(pos - room_2.pos.x))
            self.w = 3
            self.h = int(abs(room_1.pos.y - room_2.pos.y) - ((room_1.h+1)/2 + 3 + (room_2.h+1)/2)) - 1
            pos = room_1.pos - (-round(pos - room_1.pos.x), (room_1.h+2) / 2 + 1.5 + self.h / 2)
            WallCreator.__init__(self, pos, self.w + 2, self.h, room_type)

            self.rect = WoodenEngine.pygame.Rect(0, 0,
                                                 (self.w + 3) * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE,
                                                 self.h * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE)
            self.rect.center = (self.pos - WoodenEngine.CAMERA.get_global_pos()) * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE + WoodenEngine.PLAYER_START_POS

            self.generate_vertical_wall((0, 0), self.h+1, mods=[WallCreator.Mod.WITHOUT_END])
            self.generate_vertical_wall((self.w + 1, 0), self.h+1, mods=[WallCreator.Mod.WITHOUT_END])

        hallways.add(self)

    def kill(self):
        for wall in self.walls:
            wall.kill()
        super().kill()

    def get_pose(self):
        return self.pos

    def update(self):
        if self.horizontal:
            for cell_row in self.cells:
                for cell in cell_row:
                    cell.update(self.pos, self.w, self.h + 4)
            if WoodenEngine.HIT_BOXES:
                self.rect.center = (self.pos - WoodenEngine.CAMERA.get_global_pos()) * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE + WoodenEngine.PLAYER_START_POS
                WoodenEngine.pygame.draw.rect(WoodenEngine.LAYERS["Hit_boxes"], (0, 0, 255), self.rect, 10)
        else:
            for cell_row in self.cells:
                for cell in cell_row:
                    cell.update(self.pos, self.w + 2, self.h-1)
            if WoodenEngine.HIT_BOXES:
                self.rect.center = (self.pos - WoodenEngine.CAMERA.get_global_pos()) * WoodenEngine.GLOBAL_SCALE * WoodenEngine.UNIT_SCALE + WoodenEngine.PLAYER_START_POS
                WoodenEngine.pygame.draw.rect(WoodenEngine.LAYERS["Hit_boxes"], (0, 0, 255), self.rect, 10)


class Stairs(WoodenEngine.GameObject):
    def __init__(self, _id, parent):
        super().__init__((0, 0), ROOM_CREATOR[_id].stairs, 0, (3, 3), (0, 0), collider_size=(3, 3), tag="exit", parent=parent)

    def exit(self):
        new_dungeon()


class HomeDoor(WoodenEngine.GameObject):
    def __init__(self, _id, parent):
        super().__init__((0, -start_room_prefab["height"]/2-1), ROOM_CREATOR[_id].home_door, 0, (5, 4), (0, 0), collider_size=(5, 2), tag="home", parent=parent)

    def home(self):
        go_to_start_floor()


class Doors(WoodenEngine.GameObject):
    def __init__(self, pos, _id, layer, parent, is_horizontal):
        self.is_horizontal = is_horizontal
        if self.is_horizontal:
            self.animations = ROOM_CREATOR[_id].horizontal_door_animations
            super().__init__(pos, self.animations[2].sprite, layer, (3, 2), (0, 0.5), collider_size=(3, 0.3), parent=parent)
            self.background = WoodenEngine.GameObject((0, 0), ROOM_CREATOR[_id].door_backgrounds[1], 0, (3, 2), parent=self)
        else:
            self.animations = ROOM_CREATOR[_id].vertical_door_animations
            super().__init__(pos, self.animations[2].sprite, layer, (1, 4), (0, 1), collider_size=(0.3, 4), parent=parent)
            self.background = WoodenEngine.GameObject((0, 0), ROOM_CREATOR[_id].door_backgrounds[0], 0, (1, 4), parent=self)
        self.animator = Anim.Animator(self)
        self.set_open_state()

    def kill(self):
        self.background.kill()
        super().kill()

    def open(self):
        self.animator.play(self.animations[0])

    def close(self):
        self.animator.play(self.animations[1])

    def set_open_state(self):
        self.animator.play(self.animations[2])
        WoodenEngine.OBSTACLES.remove(self)

    def set_close_state(self):
        self.animator.play(self.animations[3])
        WoodenEngine.OBSTACLES.add(self)


def create_hallway(room_1, room_2, room_type):
    should_swap = False
    x_edges = [room_1.pos.x - room_1.w / 2, room_1.pos.x + room_1.w / 2,
               room_2.pos.x - room_2.w / 2, room_2.pos.x + room_2.w / 2]
    sorted_x_edges = sorted(x_edges)
    cross = sorted_x_edges[2] - sorted_x_edges[1]
    cross_pos = sorted_x_edges[1] + 0.5 + cross // 2
    if x_edges[0] <= cross_pos <= x_edges[1]:
        if cross >= 5:
            horizontal = False
            if room_1.pos.y < room_2.pos.y:
                should_swap = True
        else:
            return False
    else:
        y_edges = [room_1.pos.y - room_1.h / 2, room_1.pos.y + room_1.h / 2,
                   room_2.pos.y - room_2.h / 2, room_2.pos.y + room_2.h / 2]
        sorted_y_edges = sorted(y_edges)
        cross = sorted_y_edges[2] - sorted_y_edges[1]
        cross_pos = sorted_y_edges[1] + 0.5 + cross // 2
        if y_edges[0] <= cross_pos <= y_edges[1]:
            cross = sorted_y_edges[2] - sorted_y_edges[1]
            if cross >= 5:
                horizontal = True
                if room_1.pos.x > room_2.pos.x:
                    should_swap = True
            else:
                return False
        else:
            return False

    if should_swap:
        Hallway(room_2, room_1, room_type, horizontal, cross_pos)
    else:
        Hallway(room_1, room_2, room_type, horizontal, cross_pos)
    return True


def create_room(pos, prefab, room_type):
    room = Room(prefab["width"], prefab["height"], pos, room_type, prefab)
    if not WoodenEngine.pygame.sprite.spritecollide(room, rooms, False, WoodenEngine.pygame.sprite.collide_rect) and not WoodenEngine.pygame.sprite.spritecollide(room, hallways, False, WoodenEngine.pygame.sprite.collide_rect):
        rooms.add(room)
        return room
    else:
        return False


def generate_dungeon(seed, target_room_count, prefabs, room_type):
    random_generator = random.Random()
    random_generator.seed(seed)

    generated_rooms = []

    processing_queue = collections.deque()

    start_pos = (0, 0)
    start_room = create_room(start_pos, start_room_prefab, room_type)
    start_room.create_exit("upper", 0)
    WoodenEngine.OBSTACLES.add(HomeDoor(room_type, start_room))

    generated_rooms.append(start_room)

    direction_amount = int(random_generator.uniform(1, 3))
    directions = ['E', 'S', 'W']
    new_directions = []
    for i in range(direction_amount):
        _dir = random_generator.choice(directions)
        new_directions.append(_dir)
        directions.remove(_dir)

    for direction in new_directions:
        processing_queue.append((start_room, direction))

    opposite_direction = {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}

    while processing_queue and len(generated_rooms) < target_room_count:
        parent_room, direction = processing_queue.popleft()

        if not len(generated_rooms) == target_room_count - 1:
            new_prefab = random_generator.choice(prefabs)

            choose = True
            while choose:
                directions = new_prefab.get("directions", False)
                if directions:
                    if opposite_direction[direction] in directions:
                        choose = False
                    else:
                        new_prefab = random_generator.choice(prefabs)
                else:
                    choose = False
        else:
            new_prefab = end_room_prefab

        parent_w, parent_h = parent_room.w, parent_room.h
        new_w, new_h = new_prefab['width'], new_prefab['height']

        gap_dist = 2
        random_hallway_length = random_generator.uniform(0, 7)

        if direction in ['N', 'S']:
            cy = parent_room.pos.y + (parent_h + new_h + 8) / 2 + gap_dist + random_hallway_length
            if direction == 'N':
                cy = parent_room.pos.y - (parent_h + new_h + 8) / 2 - gap_dist - random_hallway_length

            max_abs_offset = (parent_w + new_w) / 2.0 - 5.0
            if max_abs_offset < 0:
                max_abs_offset = 0

            random_offset = random_generator.uniform(-max_abs_offset, max_abs_offset)
            cx = parent_room.pos.x + random_offset

            new_pos = (int(round(cx)), int(round(cy)))

        else:
            cx = parent_room.pos.x + (parent_w + new_w + 4) / 2 + gap_dist + random_hallway_length
            if direction == 'W':
                cx = parent_room.pos.x - (parent_w + new_w + 4) / 2 - gap_dist - random_hallway_length

            max_abs_offset = (parent_h + new_h) / 2.0 - 5.0
            if max_abs_offset < 0:
                max_abs_offset = 0

            random_offset = random_generator.uniform(-max_abs_offset, max_abs_offset)
            cy = parent_room.pos.y + random_offset

            new_pos = (int(round(cx)), int(round(cy)))

        new_room = create_room(new_pos, new_prefab, room_type)

        if new_room:
            generated_rooms.append(new_room)
            create_hallway(parent_room, new_room, room_type)
            if len(generated_rooms) == target_room_count:
                global END_ROOM
                END_ROOM = new_room
                WoodenEngine.OBSTACLES.add(Stairs(room_type, END_ROOM))

            direction_amount = int(random_generator.uniform(2, 4))

            directions = new_prefab.get("directions", False)
            if not directions:
                directions = ['N', 'E', 'S', 'W']
            else:
                directions = directions.copy()

            new_directions = []
            for i in range(direction_amount):
                if len(directions) > 0:
                    _dir = random_generator.choice(directions)
                    new_directions.append(_dir)
                    directions.remove(_dir)
                else:
                    break

            for new_direction in new_directions:
                if new_direction != opposite_direction[direction]:
                    processing_queue.append((new_room, new_direction))


def generate_alphanumeric_seed(length=10):
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for i in range(length))


def start():
    global ROOM_CREATOR
    ROOM_CREATOR.append(GreenRoomCreator())
    ROOM_CREATOR.append(GreyRoomCreator())
    new_dungeon()


def go_to_start_floor():
    global dungeon_flour
    dungeon_flour = 0
    WoodenEngine.click_keys.clear()
    WoodenEngine.PLAYER.pos = WoodenEngine.pygame.Vector2(0, 0)
    WoodenEngine.CAMERA.target = WoodenEngine.PLAYER
    WoodenEngine.CAMERA.updated = False
    WoodenEngine.CAMERA.get_global_pos()
    WoodenEngine.PLAYER.update()
    clear_dungeon()
    new_dungeon()


def new_dungeon():
    global dungeon_flour, SEED
    if dungeon_flour > -1:
        clear_dungeon()
        InventoryManager.clear_dropped_items()
        WoodenEngine.PLAYER.pos = WoodenEngine.pygame.Vector2(0, 0)
        WoodenEngine.CAMERA.target = WoodenEngine.PLAYER
        WoodenEngine.CAMERA.updated = False
        WoodenEngine.CAMERA.get_global_pos()
        WoodenEngine.PLAYER.update()
    else:
        SEED = generate_alphanumeric_seed()
        dungeon_flour = 0

    seed = SEED + f"{dungeon_flour}"

    if dungeon_flour > 9:
        dungeon_flour = 0

    room_type = 0
    if dungeon_flour > 4:
        room_type = 1

    generate_dungeon(seed, 10, room_prefabs[room_type], room_type)
    for room in rooms:
        room.create_room()
    dungeon_flour += 1
    InventoryManager.INTERFACE.change_flour_num(room_type, dungeon_flour)


def clear_dungeon():
    for room in rooms:
        for child in room.children:
            child.kill()
        room.kill()
    for hallway in hallways:
        hallway.kill()


def close_doors():
    for room in rooms:
        for door in room.doors:
            door.close()


def open_doors():
    for room in rooms:
        for door in room.doors:
            door.open()


def update():
    rooms.update()
    hallways.update()
