<<<<<<< HEAD
# Анализ кода для реализации системы брони
## Dragon's Treathure — WoodenEngine

---

## 1. Архитектура движка (WoodenEngine.py)

### GameObject — базовая сущность всего
```python
GameObject(pos, image, layer, size, collider_pos, collider_size, tag, parent, active, rot)
```
- Наследуется от `pygame.sprite.Sprite`
- Добавляется в `LAYERS["Game"]` (ActiveLayeredUpdates) и `GAME_OBJECTS`, `ALL_OBJECTS`
- `edit(image)` — меняет спрайт объекта
- `set_active(bool)` — включает/выключает отрисовку
- `get_pose()` — возвращает мировую позицию с учётом parent
- `parent` — если не 0, то объект двигается/позиционируется относительно родителя
- `children` — список дочерних объектов
- `components` — список компонентов (RigidBody, Animator и т.д.)
- Размер объекта задаётся в игровых единицах (size), масштабируется через `rescale_image()`

### Слои (порядок отрисовки)
1. `Background` — фон (просто Surface)
2. `Game` — `ActiveLayeredUpdates`, слой по умолчанию для GameObject
3. `Top` — поверх Game (просто Surface, не содержит спрайтов-групп)
4. `Upper Game` — `ActiveLayeredUpdates`, для объектов "над игрой"
5. `Hit_boxes` — отладка

### Важные глобальные переменные
- `PLAYER` — глобальный указатель на игрока
- `CAMERA` — камера, которая следит за PLAYER
- `GLOBAL_SCALE`, `UNIT_SCALE` — системы масштабирования
- `rescale_image()` — основной способ загрузки спрайтов
- `change_layer_of_object(obj, layer)` — перемещает между "Game" и "Upper Game"

---

## 2. Игрок (Creatures.py, класс Player, строка 1199)

### Иерархия наследования
```
GameObject → DamageableObject (добавляет hp, hit_box, rb, shadow, direction, hit_flash)
           → Player
```

### Создание и важные поля
```python
def __init__(self, pos):
    super().__init__(100, 20, pos, None, 3, (1, 1), (0.4, 0.8), ...)
    # layer=3, size=(1,1), hit_box_size=(0.4, 0.8)
    
    self.animator = Anim.Animator(self)  # Аниматор привязан к САМОМУ Player
    
    self.animation_folder = "Sprites/PlayerAnimations"
    self.animations = [
        Anim.Animation(folder, 'LeftRun', 6, 0.5, size),          # 0
        Anim.Animation(folder, 'PlayerDefaultPoseLeft', 8, 1.6, size),  # 1
        Anim.Animation(folder, 'PlayerDefaultPoseRight', 8, 1.6, size), # 2
        Anim.Animation(folder, 'RightRun', 6, 0.5, size)          # 3
    ]
    
    # Дочерние объекты — хитбоксы меча (sword_hits)
    # индикатор (indicator)
```

**moveAnimID**: 0=LeftRun, 1=LeftPose, 2=RightPose, 3=RightRun

### Анимация игрока
- `self.animator` — компонент типа `Animator`
- `self.animator.play(animation, speed)` — начинает/переключает анимацию
- `Animator.update()` вызывается через `super().update()` → `components[i].update()`
- Animator вызывает `self.gameObject.edit(image)` — меняет спрайт на самом Player

### Дочерние объекты Player
1. `self.indicator` — GameObject, parent=self, layer=0, вынесен в "Top"
2. `self.sword_hits[4]` — GameObject, parent=self, layer=3, коллайдеры для ударов
   - Каждый имеет свой `sword_animators[i]` и `sword_animations[i]`
3. `self.shadow` (унаследован от DamageableObject через GameObject)

---

## 3. Система анимаций (Animator.py)

### Animation
```python
Animation(folder, name, sprite_count, duration, size, flags={})
```
- Загружает кадры: `{folder}/{name}/{name}_{i}.png`
- `is_animation = True`
- Флаги: `{номер_кадра: (функция, "self"/объект), "end": ...}`

### StaticAnimation
```python
StaticAnimation(folder, name, size)
```
- Загружает один спрайт: `{folder}/{name}/{name}.png`
- `is_animation = False`

### Animator
```python
Animator(game_object)
```
- Добавляется в `game_object.components`
- `play(anim, speed=1)` — начинает проигрывание
- `update()` — переключает кадры, меняет `game_object.image` через `game_object.edit()`
- `reset()` — сбрасывает анимацию

---

## 4. Система предметов (Items.py)

### Item (базовый)
```python
Item(id, name, max_amount=20, type="default")
```
- Регистрируется в `Item.ALL_ITEMS[id]` и `Item.ALL_ITEMS_ID[name]`
- `self.sprite` — масштабированная иконка для инвентаря (Slot.ITEM_IMAGE_SIZE)
- `self.type` — строка, определяет поведение (проверяется в Player.update)

### MeleeWeaponItem(id, name, damage, force, speed, type="melee_weapon")
- `max_amount=1`, добавляет `damage`, `force`, `speed_of_attack`

### ConsumableItem(id, name, heal, damage=0, max_amount=20, type="consumable")
- Имеет метод `consume(player)`

### Регистрация предметов (Item.load):
```python
Item(0, "Slime", 20)
ConsumableItem(1, "Jelly", 5, max_amount=10)
MeleeWeaponItem(2, "Wooden Cosh", 5, 10, 0.5)
# и т.д.
```

---

## 5. Инвентарь (InventoryManager.py)

### Структура
- `SLOTS` — 20 слотов в инвентаре
- `HOT_SLOTS` — 5 слотов быстрого доступа (внизу экрана)
- `ALL_SLOTS = SLOTS + HOT_SLOTS`
- `target_slot` — выбранный слот (для перемещения)
- `target_hot_slot_id` — активный хот-слот (0-4)

### Slot
```python
Slot(parent, pos)
```
- Хранит `item` (объект Item), `amount`, `target`
- `edit(item, amount)` — обновляет слот, устанавливает иконку
- `left_click()` / `right_click()` — логика перемещения/деления
- `ITEM_IMAGE_SIZE` — размер иконки предмета в слоте

### Interface (HUD)
```python
Interface()  # Menu, layer=0
```
- Содержит: хот-бар (5 HotSlot'ов), HP бар, счётчик этажа
- Создаётся при `InventoryManager.create_interface()` (из Player.__init__)

### Важные функции
- `add_item(item_id, amount)` — добавить предмет в слоты
- `push_item_in_inventory(item_id, amount)` — добавить с учётом стаков
- `get_target_hot_slot_item()` — получить предмет из активного хот-слота
- `consume_item_from_arm(player)` — использовать расходник

---

## 6. CanvasManager.py (UI система)

```python
EmptyUI(pos, size, parent, layer)  # Базовый UI
UI(parent, image, pos, size, color)  # Видимый UI элемент
Button(parent, image, pos, size, color, left_func, middle_func, right_func)  # Кликабельный
Menu(layer)  # Полноэкранное меню
```

- Все UI элементы рендерятся на отдельную поверхность `CANVAS`
- `CANVAS_SCALE = 2.5` — множитель размера UI
- `menus` — `ActiveLayeredUpdates` для всех меню

---

## 7. План реализации системы брони

### 7.1. Типы брони (3 вида × 3 части тела)
| Тип | Шлем | Нагрудник | Штаны |
|-----|------|-----------|-------|
| Алмазный | DiamondHelmet | DiamondChestplate | DiamondPants |
| Золотой | GoldHelmet | GoldChestplate | GoldPants |
| Железный | IronHelmet | IronChestplate | IronPants |

### 7.2. Структура спрайтов (когда появятся)

```
Sprites/PlayerAnimations/
├── LeftRun/ (6 кадров — обычные, с волосами)
├── PlayerDefaultPoseLeft/ (8 кадров — с волосами)
├── PlayerDefaultPoseRight/ (8 кадров — с волосами)
├── RightRun/ (6 кадров — с волосами)
│
├── BaldLeftRun/ (6 кадров — лысый, для шлема)
├── BaldPlayerDefaultPoseLeft/ (8 кадров — лысый)
├── BaldPlayerDefaultPoseRight/ (8 кадров — лысый)
├── BaldRightRun/ (6 кадров — лысый)
│
├── ArmorOverlays/  ← сюда кладём спрайты наложения
│   ├── Helmets/
│   │   ├── DiamondHelmet_LeftRun/ (6 кадров)
│   │   ├── DiamondHelmet_LeftPose/ (8 кадров)
│   │   ├── DiamondHelmet_RightPose/ (8 кадров)
│   │   ├── DiamondHelmet_RightRun/ (6 кадров)
│   │   ├── GoldHelmet_*/ ...
│   │   └── IronHelmet_*/ ...
│   ├── Chestplates/
│   │   ├── DiamondChestplate_*/ ...
│   │   ├── GoldChestplate_*/ ...
│   │   └── IronChestplate_*/ ...
│   └── Pants/
│       ├── DiamondPants_*/ ...
│       ├── GoldPants_*/ ...
│       └── IronPants_*/ ...
│
└── Items/  ← иконки для инвентаря
    ├── diamond_chestplate.png
    ├── gold_chestplate.png
    └── iron_chestplate.png
```

### 7.3. Новая система классов

#### ArmorItem (базовый класс брони)
```python
class ArmorItem(Item):
    def __init__(self, _id, name, armor_type, defense, sprite_name):
        # armor_type: "helmet" | "chestplate" | "pants"
        # ... регистрируется в Item.ALL_ITEMS
```

Рекомендуемые id:
- Шлемы: 10 (Diamond Helmet), 11 (Gold Helmet), 12 (Iron Helmet)
- Нагрудники: 13 (Diamond Chestplate), 14 (Gold Chestplate), 15 (Iron Chestplate)
- Штаны: 16 (Diamond Pants), 17 (Gold Pants), 18 (Iron Pants)

#### ArmorOverlay — оверлейные объекты на Player
Создаются в Player.__init__ как дочерние:
```python
self.helmet_overlay = GameObject((0, 0), None, 4, (1, 1), parent=self, active=False)
self.helmet_overlay_animator = Anim.Animator(self.helmet_overlay)

self.chestplate_overlay = GameObject((0, 0), None, 4, (1, 1), parent=self, active=False)
self.chestplate_overlay_animator = Anim.Animator(self.chestplate_overlay)

self.pants_overlay = GameObject((0, 0), None, 4, (1, 1), parent=self, active=False)
self.pants_overlay_animator = Anim.Animator(self.pants_overlay)
```

**Важно про layer**: оверлеи должны быть выше layer=3 (игрок), но не конфликтовать с меч-хитами. Рекомендую layer=4.

### 7.4. Логика шлема (самая сложная часть)

Когда шлем надет:
1. Основная анимация Player переключается на "лысый" вариант (BaldLeftRun и т.д.)
2. Оверлей шлема включается и анимируется ПОВЕРХ

Когда шлем снят:
1. Основная анимация возвращается к обычной (с волосами)
2. Оверлей шлема выключается

**Как синхронизировать анимации**:  
При смене анимации игрока (set_anim) — если шлем надет, нужно:
- Выбрать Bald-версию анимации для Player
- Выбрать соответствующую анимацию шлема для helmet_overlay

```python
# Псевдокод логики в set_anim():
helmet_type = self.equipped_helmet  # None / "diamond" / "gold" / "iron"

if helmet_type:
    # Игрок показывает ЛЫСУЮ анимацию
    balds = self.bald_animations[self.moveAnimID]
    self.animator.play(balds)
    
    # Шлем показывает свою анимацию поверх
    helmet_anim = self.helmet_anims[helmet_type][self.moveAnimID]
    self.helmet_overlay_animator.play(helmet_anim)
else:
    # Обычная анимация
    self.animator.play(self.animations[self.moveAnimID])
    self.helmet_overlay.set_active(False)
```

### 7.5. Логика нагрудников и штанов

Проще — они просто накладываются поверх анимаций Player.

У каждого своя анимация для 4х направлений (LeftRun, LeftPose, RightPose, RightRun).

```python
# В set_anim():
if self.equipped_chestplate:
    chest_anim = self.chestplate_anims[chest_type][self.moveAnimID]
    self.chestplate_overlay_animator.play(chest_anim)
    self.chestplate_overlay.set_active(True)
else:
    self.chestplate_overlay.set_active(False)

# Аналогично для штанов
```

### 7.6. Экипировка брони (как игрок надевает/снимает)

**Вариант A (drag-and-drop)**: Перетаскивание предмета на специальный Armor-слот в UI (нужно будет создать ArmorInterface).

**Вариант B (клик ПКМ)**: ПКМ по предмету брони в инвентаре — надевает. ПКМ по экипированной броне — снимает.

**Вариант C (слоты экипировки)**: Создать 3 фиксированных слота в интерфейсе (шлем, нагрудник, штаны), куда можно перетаскивать броню.

Рекомендуемый **вариант B+C**: 3 слота экипировки в интерфейсе инвентаря (как в Minecraft), плюс клик ПКМ для быстрого надевания.

### 7.7. Иконки нагрудников

Для инвентаря нужно добавить спрайты в `Sprites/Items/`:
- `diamond_chestplate.png`
- `gold_chestplate.png`
- `iron_chestplate.png`

Загрузить в `Item.load()` как обычные предметы.

Для шлемов и штанов иконки тоже нужны, если они будут отдельными предметами.

### 7.8. Создание ArmorItem в Items.py

```python
class ArmorItem(Item):
    def __init__(self, _id, name, armor_type, defense, material, max_amount=1):
        super().__init__(_id, name, max_amount, "armor")
        self.armor_type = armor_type  # "helmet" | "chestplate" | "pants"
        self.defense = defense
        self.material = material  # "diamond" | "gold" | "iron"

# В Item.load():
ArmorItem(10, "Diamond Helmet", "helmet", 5, "diamond")
ArmorItem(11, "Gold Helmet", "helmet", 3, "gold")
ArmorItem(12, "Iron Helmet", "helmet", 4, "iron")
ArmorItem(13, "Diamond Chestplate", "chestplate", 5, "diamond")
ArmorItem(14, "Gold Chestplate", "chestplate", 3, "gold")
ArmorItem(15, "Iron Chestplate", "chestplate", 4, "iron")
ArmorItem(16, "Diamond Pants", "pants", 5, "diamond")
ArmorItem(17, "Gold Pants", "pants", 3, "gold")
ArmorItem(18, "Iron Pants", "pants", 4, "iron")
```

### 7.9. Хранение экипировки на Player

```python
self.equipped_helmet = None     # объект ArmorItem или None
self.equipped_chestplate = None
self.equipped_pants = None
```

### 7.10. Player.update — обработка кликов по броне

При ПКМ по предмету брони в инвентаре:
```python
def equip_armor(self, armor_item):
    if armor_item.armor_type == "helmet":
        # Снять старый шлем обратно в инвентарь, надеть новый
        old = self.equipped_helmet
        self.equipped_helmet = armor_item
        # обновить оверлей
    # ...
```

### 7.11. Загрузка анимаций брони

В классе Player нужно добавить:
```python
# Bald-анимации (лысый игрок под шлемом)
self.bald_animations = [
    Anim.Animation(folder, 'BaldLeftRun', 6, 0.5, size),
    Anim.Animation(folder, 'BaldPlayerDefaultPoseLeft', 8, 1.6, size),
    Anim.Animation(folder, 'BaldPlayerDefaultPoseRight', 8, 1.6, size),
    Anim.Animation(folder, 'BaldRightRun', 6, 0.5, size)
]

# Анимации шлемов
self.helmet_anims = {
    "diamond": [...],  # 4 анимации по направлениям
    "gold": [...],
    "iron": [...]
}

# Анимации нагрудников
self.chestplate_anims = {
    "diamond": [...],
    "gold": [...],
    "iron": [...]
}

# Анимации штанов
self.pants_anims = {
    "diamond": [...],
    "gold": [...],
    "iron": [...]
}
```

Каждая — массив из 4х анимаций: [LeftRun, LeftPose, RightPose, RightRun].

### 7.12. Модификации в Player.set_anim()

```python
def set_anim(self):
    ... определение moveAnimID как сейчас ...

    if self.equipped_helmet:
        # Лысая анимация
        self.animator.play(self.bald_animations[self.moveAnimID])
        # Шлем поверх
        mat = self.equipped_helmet.material
        self.helmet_overlay_animator.play(self.helmet_anims[mat][self.moveAnimID])
        self.helmet_overlay.set_active(True)
    else:
        self.animator.play(self.animations[self.moveAnimID])
        self.helmet_overlay.set_active(False)

    if self.equipped_chestplate:
        mat = self.equipped_chestplate.material
        self.chestplate_overlay_animator.play(self.chestplate_anims[mat][self.moveAnimID])
        self.chestplate_overlay.set_active(True)
    else:
        self.chestplate_overlay.set_active(False)

    if self.equipped_pants:
        mat = self.equipped_pants.material
        self.pants_overlay_animator.play(self.pants_anims[mat][self.moveAnimID])
        self.pants_overlay.set_active(True)
    else:
        self.pants_overlay.set_active(False)
```

---

## 8. Порядок внедрения

### Этап 1: Подготовка спрайтов
- [ ] Положить отрисованные спрайты в соответствующие папки

### Этап 2: Класс ArmorItem
- [ ] Создать `ArmorItem(Item)` в Items.py
- [ ] Зарегистрировать все 9 предметов брони в `Item.load()`
- [ ] Добавить иконки для нагрудников (шлемов и штанов — если они нужны как предметы)

### Этап 3: Оверлейные объекты
- [ ] Создать `self.helmet_overlay`, `self.chestplate_overlay`, `self.pants_overlay` в Player.__init__
- [ ] Создать и привязать аниматоры
- [ ] Загрузить bald-анимации и анимации брони

### Этап 4: Логика экипировки
- [ ] Реализовать `equip_armor()` / `unequip_armor()` на Player
- [ ] Создать слоты экипировки в UI (или ПКМ-обработчик)
- [ ] Интегрировать с InventoryManager

### Этап 5: Рендеринг
- [ ] Модифицировать `Player.set_anim()` для переключения анимаций
- [ ] Настроить layer для оверлеев

### Этап 6: Тестирование
- [ ] Проверить все 4 направления движения
- [ ] Проверить переключение анимаций (бег ↔ простой)
- [ ] Проверить надевание/снимание
- [ ] Проверить иконки в инвентаре

---

## 9. Спрайты, которые нужны от Олега

Для КАЖДОГО типа брони (diamond, gold, iron) нужно:
1. **Шлем**: 4 анимации × (LeftRun 6 кадров, LeftPose 8, RightPose 8, RightRun 6) = 28 PNG
2. **Нагрудник**: 4 анимации × то же = 28 PNG
3. **Штаны**: 4 анимации × то же = 28 PNG

Итого для 3 типов: 3 × 3 × 28 = 252 PNG ≈ нормально, если спрайты маленькие.

**Лысые анимации игрока**: BaldLeftRun (6), BaldLeftPose (8), BaldRightPose (8), BaldRightRun (6) = 28 PNG.

**Иконки** (минимум): diamond_chestplate.png, gold_chestplate.png, iron_chestplate.png для инвентаря.

---

## 10. Зависимости (какие файлы менять)

| Файл | Что менять |
|------|-----------|
| `Items.py` | Добавить класс `ArmorItem`, зарегистрировать 9 предметов |
| `Creatures.py` | Player: добавить оверлеи, аниматоры, bald-анимации, анимации брони, логику экипировки |
| `InventoryManager.py` | Добавить слоты экипировки / ПКМ-обработчик для брони |
| `CanvasManager.py` | Добавить UI для слотов экипировки (если нужен) |
| `WoodenEngine.py` | Не требуется (уже есть всё необходимое) |

---

## 11. Защита от багов / сложные моменты

1. **Аниматор сбрасывается при переключении** — Animator.play() перезапускает анимацию с 0 кадра. Если при каждом update-set_anim это происходит, анимация будет дёргаться. Нужно либо проверять, не проигрывается ли уже та же анимация, либо синхронизировать позицию кадра между Player и оверлеем.

   Решение: Animator.play() проверяет `self.current_animation.name != animation.name` — так что если анимация та же, она не перезапускается. Хорошо.

2. **Оверлеи должны синхронизироваться по фрейму** — кадр шлема должен соответствовать кадру тела. Можно сделать обёртку, которая синхронизирует аниматоры, или хранить общий таймер.

3. **Совмещение брони** — если игрок надевает шлем + нагрудник + штаны, все 3 оверлея должны отображаться одновременно. layer=4 для всех, порядок добавления в children определит порядок отрисовки.

4. **Смерть игрока** — при смерти (death) инвентарь очищается, но не сбрасывается экипировка. Нужно добавить `unequip_all()`.

5. **Выпадение брони** — добавить в дроп-таблицы врагов предметы брони.

---

*README составлен: анализ проведён по состоянию кода на 25 мая 2026 года.*
*Автор: Кай (агент Hermes)*
=======
# Dragon's Treasure: Armor System Roadmap
## Objective
Implement a dynamic armor system where equipped items (chestplates, helmets, etc.) are visually rendered on the player sprite, synchronized with animations.
## Current Progress
- [x] Initial roadmap created.
- [x] Repository cloned and `feature/armor-system` branch created.
- [x] Updated `Creatures.py` with `chestplate_overlay` synchronization logic.
- [x] Integrated inventory right-click support for equipping armor.
- [x] **Damage Calculation Logic**: Implemented flat damage reduction formula in `Creatures.py` with a minimum 1 damage floor.
- [x] **Armor UI Placeholders**: Added defense value rendering to the HUD in `InventoryManager.py`.
- [x] **Bald Sprite Fallback Logic**: Implemented robust suffix-based folder fallback in `Animator.py` and `Creatures.py`.
## New Requirements
- **Helmet/Hair Clipping Prevention**: When a helmet is equipped, the player's base sprites/animations must swap to a "bald" version. This prevents long hair from clipping through the helmet model.
	- *Implementation Detail*: The `Animator` should support a directory suffix modifier (e.g., `_bald`) triggered by the helmet equipment state.
## Next Steps
- [x] Implement helmet overlay rendering in `Creatures.py`.
- [x] Integrate the `_bald` sprite swapping logic in the `Player` class and `Animator`.
- [ ] Create/Assign "bald" versions of player sprites in the assets folder.
- [ ] Test synchronization of multiple armor layers (Helmet + Chestplate).
- [ ] Drop in remaining sprite assets for all armor tiers (Iron, Gold, Diamond).
>>>>>>> a7a2e3f38d5d99f929158bb25ff115d48f1725a3
