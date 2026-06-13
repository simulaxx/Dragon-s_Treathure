import WoodenEngine
import CanvasManager
import Items
import math

INVENTORY_MENU = None
INTERFACE = None

SLOTS_AMOUNT = 20
SLOTS = []
HOT_SLOTS = []
ALL_SLOTS = []
START_INVENTORY = [("Wooden Cosh", 1)]

target_slot = None
target_hot_slot_id = 0
can_change_hot_slot = True

POSSIBLE_ITEMS_FOR_PICK_UP = {}
EMPTY_SLOTS = SLOTS_AMOUNT
INVENTORY_IS_DIRTY = False

DROPPED_ITEMS = WoodenEngine.pygame.sprite.Group()


class Interface(CanvasManager.Menu):
    HP_BAR_RAM = None
    HP_BAR_ALPHA_RAM = None
    FLOOR_ICON = None

    @staticmethod
    def load():
        Interface.HP_BAR_RAM = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(
            WoodenEngine.os.path.join(InventoryMenu.INVENTORY_SPRITE_FOLDER, f"player_hp_bar_ram.png")), CanvasManager.CANVAS_SCALE * 0.5,
            True, w=320, h=64).convert()
        Interface.FLOOR_ICON = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(
            WoodenEngine.os.path.join(WoodenEngine.SPRITE_FOLDER, f"floor_counter.png")),
            CanvasManager.CANVAS_SCALE * 0.5,
            True, w=32, h=32).convert()

    def __init__(self):
        super().__init__(0)
        _w = WoodenEngine.WIDTH
        _h = WoodenEngine.HEIGHT

        self.default_font = WoodenEngine.pygame.font.SysFont(None, int(17 * WoodenEngine.GLOBAL_SCALE * CanvasManager.CANVAS_SCALE))
        text_rect = self.default_font.render("2-5", True, (255, 255, 255)).get_rect()
        self.floor_counter_background = CanvasManager.UI(self, self.BUTTON, pos=(Slot.SLOT_SIZE*0.75, Slot.SLOT_SIZE + text_rect.height),
                                              size=(48, 22))
        self.floor_counter = CanvasManager.UI(self.floor_counter_background, pos=(self.floor_counter_background.rect.width/2*1.1, self.floor_counter_background.rect.height - text_rect.height/2*2.7), size=(text_rect.width/WoodenEngine.GLOBAL_SCALE/CanvasManager.CANVAS_SCALE, text_rect.height/WoodenEngine.GLOBAL_SCALE/CanvasManager.CANVAS_SCALE), color=(255, 0, 255))
        self.floor_icon = CanvasManager.UI(self.floor_counter_background, self.FLOOR_ICON, pos=(Slot.SLOT_SIZE/4, self.floor_counter_background.rect.width/2-Slot.SLOT_SIZE/2*1.25), size=(16, 16))
        self.hp_bar = CanvasManager.UI(self,
                                           pos=(Slot.SLOT_SIZE/4, Slot.SLOT_SIZE/4),
                                           size=(Slot.SLOT_SIZE*10, Slot.SLOT_SIZE), color=(255, 0, 255))
        
        # Armor display placeholder
        self.armor_display = CanvasManager.UI(self, pos=(Slot.SLOT_SIZE/4, Slot.SLOT_SIZE*1.2), size=(Slot.SLOT_SIZE*4, Slot.SLOT_SIZE*0.5), color=(255, 0, 255))
        self.update_armor_display(0)
        
        self.change_hp_level(WoodenEngine.PLAYER.health, WoodenEngine.PLAYER.max_health)

        self.spase_between_slots = Slot.SLOT_SIZE * 0.1

        slot_amount = 5

        for i in range(slot_amount):
            pos = ((Slot.SLOT_SIZE + self.spase_between_slots) * i - (Slot.SLOT_SIZE * slot_amount + self.spase_between_slots * (slot_amount - 1)) / 2 + WoodenEngine.WIDTH/2,
                   WoodenEngine.HEIGHT - Slot.SLOT_SIZE*1.5)
            HOT_SLOTS.append(HotSlot(self, pos))

    def change_hp_level(self, hp, max_hp):
        w, h = Slot.SLOT_SIZE*10, Slot.SLOT_SIZE
        _surf = WoodenEngine.pygame.Surface((w, h))
        _surf.fill((255, 0, 255))
        WoodenEngine.pygame.draw.rect(_surf, (84, 17, 17), (Slot.SLOT_SIZE/1.9, Slot.SLOT_SIZE/3.3, w/2.535, h/2.5))
        WoodenEngine.pygame.draw.rect(_surf, (170, 0, 0), (Slot.SLOT_SIZE/1.9, Slot.SLOT_SIZE/3.3, w/max_hp*hp/2.535, h/2.5))
        _surf.blit(self.HP_BAR_RAM, (0, 0))
        _surf.set_colorkey((255, 0, 255))
        self.hp_bar.edit_image(_surf)

    def update_armor_display(self, defense):
        # Render defense value as text until sprites are ready
        text_surf = self.default_font.render(f"Defense: {defense}", True, (200, 200, 200))
        self.armor_display.edit_image(text_surf)

    def change_flour_num(self, room_type, new_flour):
        image = self.default_font.render(f"{room_type+1}-{new_flour-5*room_type}", False, (255, 255, 255))
        self.floor_counter.edit_image(image)

    def escape_pressed(self):
        return False

    def update(self):
        super().update()


class InventoryMenu(CanvasManager.Menu):
    INVENTORY_SPRITE_FOLDER = WoodenEngine.os.path.join(WoodenEngine.SPRITE_FOLDER, 'Inventory')

    INVENTORY_DROP_ZONE = None
    DROP_ZONE_SIZE = (96, 160)

    @staticmethod
    def load():
        InventoryMenu.INVENTORY_DROP_ZONE = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(
            WoodenEngine.os.path.join(InventoryMenu.INVENTORY_SPRITE_FOLDER, f"drop_zone.png")),
            CanvasManager.CANVAS_SCALE,
            True).convert()

    def __init__(self, w, h):
        super().__init__(1)
        _w = w * WoodenEngine.GLOBAL_SCALE * CanvasManager.CANVAS_SCALE
        _h = h * WoodenEngine.GLOBAL_SCALE * CanvasManager.CANVAS_SCALE

        self.background = CanvasManager.UI(self, self.BACKGROUND, pos=(WoodenEngine.WIDTH/2-_w/2, WoodenEngine.HEIGHT/2-_h/2),
                                           size=(w, h), color=(40, 50, 60))

        self.drop_zone = CanvasManager.Button(self, self.INVENTORY_DROP_ZONE, (WoodenEngine.WIDTH / 2 - _w / 2 - Slot.SLOT_SIZE * 7/2, WoodenEngine.HEIGHT / 2 - Slot.SLOT_SIZE * 5/2),
                                              self.DROP_ZONE_SIZE, left_func=drop_target_item)

        self.spase_between_slots = Slot.SLOT_SIZE * 0.1

        slot_amount = SLOTS_AMOUNT
        slot_amount_in_row = 5

        for i in range(slot_amount):
            x = i % slot_amount_in_row
            y = i // slot_amount_in_row
            pos = (Slot.SLOT_SIZE / 2 + self.spase_between_slots * (x + 1) + Slot.SLOT_SIZE * x,
                   Slot.SLOT_SIZE / 2 + self.spase_between_slots * (y + 1) + Slot.SLOT_SIZE * y)
            SLOTS.append(Slot(self.background, pos))

    def set_active(self, active):
        if not active:
            global target_slot
            if target_slot:
                target_slot.set_target(False)
                target_slot = 0
        super().set_active(active)

    def update(self):
        if WoodenEngine.click_keys.get("TAB", False):
            self.set_active((not self.active))

        super().update()


class Slot(CanvasManager.Button):
    SIZE = 32
    SLOT_SIZE = 0
    ITEM_IMAGE_SIZE = 0

    INVENTORY_SLOT_SPRITE = None
    TARGET_INVENTORY_SLOT_SPRITE = None
    HOT_TARGET_INVENTORY_SLOT_SPRITE = None

    DEFAULT_FONT = None

    @staticmethod
    def load():
        Slot.SLOT_SIZE = Slot.SIZE * CanvasManager.CANVAS_SCALE * WoodenEngine.GLOBAL_SCALE
        Slot.ITEM_IMAGE_SIZE = Slot.SIZE * 0.6

        Slot.INVENTORY_SLOT_SPRITE = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(
            WoodenEngine.os.path.join(InventoryMenu.INVENTORY_SPRITE_FOLDER, f"inventory_slot.png")), CanvasManager.CANVAS_SCALE,
            True, Slot.SIZE, Slot.SIZE).convert()
        Slot.TARGET_INVENTORY_SLOT_SPRITE = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(
            WoodenEngine.os.path.join(InventoryMenu.INVENTORY_SPRITE_FOLDER, f"target_inventory_slot.png")),
            CanvasManager.CANVAS_SCALE,
            True, Slot.SIZE, Slot.SIZE).convert()
        Slot.HOT_TARGET_INVENTORY_SLOT_SPRITE = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(
            WoodenEngine.os.path.join(InventoryMenu.INVENTORY_SPRITE_FOLDER, f"hot_target_inventory_slot.png")),
            CanvasManager.CANVAS_SCALE,
            True, Slot.SIZE, Slot.SIZE).convert()

        Slot.DEFAULT_FONT = WoodenEngine.pygame.font.SysFont(None,
                                                        int(10 * WoodenEngine.GLOBAL_SCALE * CanvasManager.CANVAS_SCALE))

    def __init__(self, parent, pos):
        super().__init__(parent, self.INVENTORY_SLOT_SPRITE, pos, (self.SIZE, self.SIZE), left_func=self.left_click, right_func=self.right_click)
        self.item = 0
        self.amount = 0
        self.target = False

        self.item_image = CanvasManager.UI(self, pos=(0.17*self.SLOT_SIZE, 0.17*Slot.SLOT_SIZE), size=(0.6*self.SLOT_SIZE, 0.6*self.SLOT_SIZE))

        text_rect = Slot.DEFAULT_FONT.render("999", True, (255, 255, 255)).get_rect()
        self.item_amount = CanvasManager.UI(self.item_image, pos=(self.SLOT_SIZE*0.55-text_rect.width/2, self.SLOT_SIZE*0.55),
                                            size=(text_rect.width, text_rect.height))

        self.item_image.set_active(False)

    def swap(self, slot):
        if self.item != slot.item:
            past_item = self.item
            past_amount = self.amount
            self.edit(slot.item, slot.amount)
            slot.edit(past_item, past_amount)
        else:
            _sum = self.amount + slot.amount
            max_amount = self.item.max_amount
            if _sum <= max_amount:
                self.edit(self.item, _sum)
                slot.edit(0, 0)
            else:
                self.edit(self.item, max_amount)
                slot.edit(slot.item, _sum - max_amount)

    def left_click(self):
        global target_slot
        if target_slot:
            target_slot.set_target(False)
            if target_slot != self:
                self.swap(target_slot)

            target_slot = 0
        elif self.item != 0:
            target_slot = self
            self.set_target(True)

    def right_click(self):
        global target_slot
        if target_slot:
            if target_slot != self:
                if self.item == target_slot.item:
                    if self.amount < self.item.max_amount:
                        if target_slot.amount-1 > 0:
                            target_slot.edit(target_slot.item, target_slot.amount-1)
                            target_slot.item_image.set_active(False)
                        else:
                            target_slot.edit(0, 0)
                            target_slot.set_target(False)
                            target_slot = 0
                        self.edit(self.item, self.amount + 1)
                elif self.item == 0:
                    self.edit(target_slot.item, 1)
                    if target_slot.amount - 1 > 0:
                        target_slot.edit(target_slot.item, target_slot.amount - 1)
                        target_slot.item_image.set_active(False)
                    else:
                        target_slot.edit(0, 0)
                        target_slot.set_target(False)
                        target_slot = 0
            else:
                target_slot.set_target(False)
                target_slot = 0

    def set_target(self, target):
        self.target = target
        if not target:
            self.edit_image(self.INVENTORY_SLOT_SPRITE)
            self.item_image.set_active(self.item != 0)
        else:
            self.edit_image(self.TARGET_INVENTORY_SLOT_SPRITE)
            self.item_image.set_active(False)

    def edit(self, item, amount):
        if self.target:
            self.edit_image(self.TARGET_INVENTORY_SLOT_SPRITE)
        else:
            self.edit_image(self.INVENTORY_SLOT_SPRITE)

        if item != 0 and amount > 0:
            self.item = item
            self.amount = amount
            self.item_image.edit_image(item.sprite)
            self.item_image.set_active(True)

            if item.max_amount > 1:
                self.item_amount.set_active(True)
                if self.amount < 10:
                    text_surf = self.DEFAULT_FONT.render("    " + str(self.amount), False, (255, 255, 255))
                elif self.amount < 100:
                    text_surf = self.DEFAULT_FONT.render("  " + str(self.amount), False, (255, 255, 255))
                else:
                    text_surf = self.DEFAULT_FONT.render(str(self.amount), False, (255, 255, 255))

                self.item_amount.edit_image(text_surf)
            else:
                self.item_amount.set_active(False)
        else:
            self.item = 0
            self.amount = 0
            self.item_image.set_active(False)

        global INVENTORY_IS_DIRTY
        INVENTORY_IS_DIRTY = True


class HotSlot(Slot):
    def __init__(self, parent, pos):
        super().__init__(parent, pos)
        self.hot_target = False

    def set_hot_target(self, target):
        self.hot_target = target
        if not target:
            self.edit_image(self.INVENTORY_SLOT_SPRITE)
        else:
            self.edit_image(self.HOT_TARGET_INVENTORY_SLOT_SPRITE)

    def left_click(self):
        if INVENTORY_MENU.active:
            super().left_click()
        else:
            set_hot_slot(HOT_SLOTS.index(self))

    def edit(self, item, amount):
        super().edit(item, amount)
        self.set_hot_target(self.hot_target)


class DroppedItem(WoodenEngine.GameObject):
    def __init__(self, item, amount, pos, can_be_picked_up=False):
        super().__init__(pos, WoodenEngine.GameObject.SHADOW, 0, (0.5, 0.5), tag="dropped_item")
        self.item = item
        self.amount = amount
        self.item_game_object = WoodenEngine.GameObject((0, -0.1), item.sprite, 1, (0.5, 0.5), parent=self)
        self.radius = 4 * WoodenEngine.UNIT_SCALE / WoodenEngine.DEFAULT_UNIT_SCALE * WoodenEngine.GLOBAL_SCALE

        self.can_be_picked_up = can_be_picked_up
        self.RESET_DISTANCE = 1

        self.speed = 1.5
        self.time = 0
        self.start_pos = self.item_game_object.pos[1]
        self.path = -0.075

        self.rb = WoodenEngine.RigidBody(self, physics=False)

        DROPPED_ITEMS.add(self)

    def play_anim(self):
        self.time += self.speed * WoodenEngine.deltaTime
        if self.time > math.pi * 2:
            self.time = self.time % (math.pi * 2)
        item_pos = self.item_game_object.pos
        self.item_game_object.pos = (item_pos[0], self.start_pos + math.cos(self.time) * self.path)

    def check_distance(self, player_pos):
        if not self.can_be_picked_up:
            if self.get_pose().distance_squared_to(player_pos) > self.RESET_DISTANCE ** 2:
                self.can_be_picked_up = True

    def update(self):
        super().update()
        self.play_anim()

    def kill(self):
        self.item_game_object.kill()
        super().kill()


def create_slot(parent, pos):
    SLOTS.append(Slot(parent, pos))


def rebuild_inventory_info():
    global EMPTY_SLOTS, POSSIBLE_ITEMS_FOR_PICK_UP
    EMPTY_SLOTS = 0
    POSSIBLE_ITEMS_FOR_PICK_UP.clear()

    for slot in ALL_SLOTS:
        if slot.amount == 0:
            EMPTY_SLOTS += 1
        else:
            space_in_stack = slot.item.max_amount - slot.amount
            if space_in_stack > 0:
                item_id = slot.item.id
                POSSIBLE_ITEMS_FOR_PICK_UP[item_id] = POSSIBLE_ITEMS_FOR_PICK_UP.get(item_id, 0) + space_in_stack


def add_item(item_id, amount):
    for slot in ALL_SLOTS:
        if slot.amount > 0 and slot.item.id == item_id:
            max_amount = slot.item.max_amount
            slot_amount = slot.amount
            if slot_amount < max_amount:
                can_add = max_amount - slot_amount
                if can_add >= amount:
                    slot.edit(slot.item, slot_amount + amount)
                    return
                else:
                    slot.edit(slot.item, max_amount)
                    amount -= can_add
    for slot in ALL_SLOTS:
        if slot.amount == 0:
            item = Items.Item.ALL_ITEMS[item_id]
            max_amount = item.max_amount
            if max_amount >= amount:
                slot.edit(item, amount)
                return
            else:
                slot.edit(item, max_amount)
                amount -= max_amount


def push_item_in_inventory(item_id, amount):
    global INVENTORY_IS_DIRTY
    if INVENTORY_IS_DIRTY:
        rebuild_inventory_info()
        INVENTORY_IS_DIRTY = False

    if POSSIBLE_ITEMS_FOR_PICK_UP.get(item_id, 0) > 0:
        if POSSIBLE_ITEMS_FOR_PICK_UP[item_id] >= amount:
            add_item(item_id, amount)
            return 0
        else:
            amount -= POSSIBLE_ITEMS_FOR_PICK_UP[item_id]
            add_item(item_id, POSSIBLE_ITEMS_FOR_PICK_UP[item_id])

    if EMPTY_SLOTS > 0:
        max_amount = Items.Item.ALL_ITEMS[item_id].max_amount
        if max_amount * EMPTY_SLOTS >= amount:
            add_item(item_id, amount)
            return 0
        else:
            last_amount = amount - max_amount * EMPTY_SLOTS
            add_item(item_id, max_amount * EMPTY_SLOTS)
            return last_amount
    else:
        return amount


def drop_target_item():
    global target_slot
    if target_slot != 0:
        pos = WoodenEngine.PLAYER.pos.x, WoodenEngine.PLAYER.pos.y
        DroppedItem(target_slot.item, target_slot.amount, pos)
        target_slot.edit(0, 0)
        target_slot.set_target(False)
        target_slot = 0


def drop_item_from_arm():
    slot = HOT_SLOTS[target_hot_slot_id]
    if slot.amount != 0:
        pos = WoodenEngine.PLAYER.pos.x, WoodenEngine.PLAYER.pos.y
        DroppedItem(slot.item, slot.amount, pos)
        slot.edit(0, 0)


def pick_up_dropped_item(mass):
    for item in mass:
        last_amount = push_item_in_inventory(item.item.id, item.amount)
        if last_amount > 0:
            item.amount = last_amount
        else:
            item.kill()


def prev_hot_slot():
    if can_change_hot_slot:
        global target_hot_slot_id
        HOT_SLOTS[target_hot_slot_id].set_hot_target(False)
        target_hot_slot_id = (len(HOT_SLOTS) + target_hot_slot_id - 1) % len(HOT_SLOTS)
        HOT_SLOTS[target_hot_slot_id].set_hot_target(True)


def next_hot_slot():
    if can_change_hot_slot:
        global target_hot_slot_id
        HOT_SLOTS[target_hot_slot_id].set_hot_target(False)
        target_hot_slot_id = (len(HOT_SLOTS) + target_hot_slot_id + 1) % len(HOT_SLOTS)
        HOT_SLOTS[target_hot_slot_id].set_hot_target(True)


def set_hot_slot(_id):
    global target_hot_slot_id
    HOT_SLOTS[target_hot_slot_id].set_hot_target(False)
    target_hot_slot_id = _id
    HOT_SLOTS[target_hot_slot_id].set_hot_target(True)


def get_target_hot_slot_item():
    return HOT_SLOTS[target_hot_slot_id].item


def consume_item_from_arm(player):
    target_hot_slot = HOT_SLOTS[target_hot_slot_id]
    target_item = target_hot_slot.item
    target_item.consume(player)
    target_hot_slot.edit(target_item, target_hot_slot.amount-1)


def create_interface():
    global INVENTORY_MENU, INTERFACE, ALL_SLOTS
    if not INTERFACE:
        INTERFACE = Interface()
        INTERFACE.set_active(True)
        INVENTORY_MENU = InventoryMenu(352, 256)
        ALL_SLOTS = SLOTS + HOT_SLOTS
        set_hot_slot(0)
        push_start_inventory()


def clear_inventory():
    for slot in ALL_SLOTS:
        slot.edit(0, 0)


def push_start_inventory():
    for item in START_INVENTORY:
        push_item_in_inventory(Items.Item.ALL_ITEMS_ID[item[0]], item[1])


def clear_dropped_items():
    for item in DROPPED_ITEMS:
        item.kill()


def start():
    Slot.load()
    Items.start()
    InventoryMenu.load()
    Interface.load()


def update():
    if WoodenEngine.click_keys.get("Q", False):
        drop_item_from_arm()

    for item in DROPPED_ITEMS:
        item.check_distance(WoodenEngine.PLAYER.get_pose())

    pickable_items = [item for item in DROPPED_ITEMS if item.can_be_picked_up]
    items_to_pickup = WoodenEngine.pygame.sprite.spritecollide(WoodenEngine.PLAYER, pickable_items, False, WoodenEngine.pygame.sprite.collide_circle)
    pick_up_dropped_item(items_to_pickup)

    if target_slot:
        pos = WoodenEngine.pygame.mouse.get_pos()
        CanvasManager.TOP_CANVAS.blit(target_slot.item_image.image, (pos[0] - Slot.SLOT_SIZE * 0.77 * 0.8, pos[1] - Slot.SLOT_SIZE*0.77*0.8))
        if target_slot.item.max_amount > 1:
            CanvasManager.TOP_CANVAS.blit(target_slot.item_amount.image, (pos[0] - Slot.SLOT_SIZE * 0.67 * 0.2, pos[1] - Slot.SLOT_SIZE * 0.3 * 0.2))
