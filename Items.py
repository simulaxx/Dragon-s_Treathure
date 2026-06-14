import CanvasManager
import InventoryManager
import WoodenEngine

SPRITE_FOLDER = WoodenEngine.os.path.join(WoodenEngine.SPRITE_FOLDER, 'Items')


class Item:
    ITEMS_SPRITES = {}
    ALL_ITEMS = {}
    ALL_ITEMS_ID = {}

    @staticmethod
    def load():
        Item.ITEMS_SPRITES["Slime"] = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(WoodenEngine.os.path.join(SPRITE_FOLDER, "slime.png")), CanvasManager.CANVAS_SCALE, True, InventoryManager.Slot.ITEM_IMAGE_SIZE, InventoryManager.Slot.ITEM_IMAGE_SIZE).convert_alpha()
        Item.ITEMS_SPRITES["Jelly"] = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(WoodenEngine.os.path.join(SPRITE_FOLDER, "jelly.png")), CanvasManager.CANVAS_SCALE, True, InventoryManager.Slot.ITEM_IMAGE_SIZE, InventoryManager.Slot.ITEM_IMAGE_SIZE).convert_alpha()
        Item.ITEMS_SPRITES["Rose"] = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(WoodenEngine.os.path.join(SPRITE_FOLDER, "rose.png")), CanvasManager.CANVAS_SCALE, True, InventoryManager.Slot.ITEM_IMAGE_SIZE, InventoryManager.Slot.ITEM_IMAGE_SIZE).convert_alpha()
        Item.ITEMS_SPRITES["Spider Eye"] = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(WoodenEngine.os.path.join(SPRITE_FOLDER, "spider_eye.png")),CanvasManager.CANVAS_SCALE, True, InventoryManager.Slot.ITEM_IMAGE_SIZE, InventoryManager.Slot.ITEM_IMAGE_SIZE).convert_alpha()
        Item.ITEMS_SPRITES["Spider Fang"] = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(WoodenEngine.os.path.join(SPRITE_FOLDER, "spider_fang.png")), CanvasManager.CANVAS_SCALE, True, InventoryManager.Slot.ITEM_IMAGE_SIZE, InventoryManager.Slot.ITEM_IMAGE_SIZE).convert_alpha()
        Item.ITEMS_SPRITES["Wooden Cosh"] = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(WoodenEngine.os.path.join(SPRITE_FOLDER, "wooden_cosh.png")), CanvasManager.CANVAS_SCALE, True, InventoryManager.Slot.ITEM_IMAGE_SIZE, InventoryManager.Slot.ITEM_IMAGE_SIZE).convert_alpha()
        Item.ITEMS_SPRITES["Slime Sword"] = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(WoodenEngine.os.path.join(SPRITE_FOLDER, "slime_sword.png")), CanvasManager.CANVAS_SCALE, True, InventoryManager.Slot.ITEM_IMAGE_SIZE, InventoryManager.Slot.ITEM_IMAGE_SIZE).convert_alpha()

        Item.ITEMS_SPRITES["Iron Chestplate"] = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(WoodenEngine.os.path.join(SPRITE_FOLDER, "iron_chestplate.png")), CanvasManager.CANVAS_SCALE, True, InventoryManager.Slot.ITEM_IMAGE_SIZE, InventoryManager.Slot.ITEM_IMAGE_SIZE).convert_alpha()
        Item.ITEMS_SPRITES["Gold Chestplate"] = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(WoodenEngine.os.path.join(SPRITE_FOLDER, "gold_chestplate.png")), CanvasManager.CANVAS_SCALE, True, InventoryManager.Slot.ITEM_IMAGE_SIZE, InventoryManager.Slot.ITEM_IMAGE_SIZE).convert_alpha()
        Item.ITEMS_SPRITES["Diamond Chestplate"] = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(WoodenEngine.os.path.join(SPRITE_FOLDER, "diamond_chestplate.png")), CanvasManager.CANVAS_SCALE, True, InventoryManager.Slot.ITEM_IMAGE_SIZE, InventoryManager.Slot.ITEM_IMAGE_SIZE).convert_alpha()

        Item(0, "Slime", 20)
        ConsumableItem(1, "Jelly", 5, max_amount=10)
        Item(6, "Rose", 20)
        Item(4, "Spider Fang", 20)
        ConsumableItem(5, "Spider Eye", 0, 5, 20)
        MeleeWeaponItem(2, "Wooden Cosh", 5, 10, 0.5)
        MeleeWeaponItem(3, "Slime Sword", 10, 7, 1)
        ArmorItem(7, "Iron Chestplate", "chestplate", 5)
        ArmorItem(8, "Gold Chestplate", "chestplate", 7)
        ArmorItem(9, "Diamond Chestplate", "chestplate", 10)

    def __init__(self, _id, name, max_amount=20, _type="default"):
        self.id = _id
        self.name = name
        self.max_amount = max_amount
        self.sprite = self.ITEMS_SPRITES[name]
        self.type = _type

        self.ALL_ITEMS[_id] = self
        self.ALL_ITEMS_ID[name] = _id


class MeleeWeaponItem(Item):
    def __init__(self, _id, name, damage, force, speed, _type="melee_weapon"):
        super().__init__(_id, name, 1, _type)
        self.damage = damage
        self.force = force
        self.speed_of_attack = speed


class ArmorItem(Item):
    def __init__(self, _id, name, armor_type, defense, max_amount=1, _type="armor"):
        super().__init__(_id, name, max_amount, _type)
        self.armor_type = armor_type
        self.defense = defense


class ConsumableItem(Item):
    def __init__(self, _id, name, heal, damage=0, max_amount=20, _type="consumable"):
        super().__init__(_id, name, max_amount, _type)
        self.heal = heal
        self.damage = damage

    def consume(self, player):
        if self.heal > 0:
            player.heal(self.heal)
        if self.damage > 0:
            player.receive_damage(self.damage)


def get_item(name):
    return Item.ALL_ITEMS[Item.ALL_ITEMS_ID[name]]


def start():
    Item.load()
