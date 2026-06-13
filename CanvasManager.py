import WoodenEngine

CANVAS = 0
TOP_CANVAS = 0
CANVAS_SCALE = 2.5

menus = WoodenEngine.ActiveLayeredUpdates()

PARAMETERS = 0


class EmptyUI:
    def __init__(self, pos, size, parent=None, layer=-1):
        self.parent = parent
        if self.parent:
            self.parent.children.append(self)
            self.parent_active = parent.active
            self.menu = parent.menu
            if layer == -1:
                self._layer = parent._layer
            else:
                self._layer = layer
        else:
            self._layer = layer
            self.parent_active = True

        self.pos = pos
        self.rect = WoodenEngine.pygame.Rect(self.get_pose(), (size[0] * CANVAS_SCALE * WoodenEngine.GLOBAL_SCALE, size[1] * CANVAS_SCALE * WoodenEngine.GLOBAL_SCALE))

        self.children = []
        self.active = True

    def set_active(self, active):
        if self.active != active:
            self.active = active
            for child in self.children:
                child.update_children(self.parent_active and self.active)

    def set_pose(self, pos):
        self.pos = pos
        self.rect.x, self.rect.y = self.get_pose()

    def get_pose(self):
        pos = (0, 0)
        if self.parent:
            pos = self.parent.get_pose()
        return (self.pos[0] + pos[0], self.pos[1] + pos[1])

    def update_children(self, parent_active):
        if self.parent_active != parent_active:
            self.parent_active = parent_active
            for child in self.children:
                child.update_children(self.parent_active and self.active)


class UI(EmptyUI, WoodenEngine.pygame.sprite.DirtySprite):
    def __init__(self, parent, image=None, pos=(0, 0), size=(100, 100), color=(255, 0, 255)):
        if image:
            image = WoodenEngine.rescale_image(image, CANVAS_SCALE, True, size[0], size[1])

        EmptyUI.__init__(self, pos, size, parent, parent._layer + 1)

        self.image = None
        self.color = None
        self.edit_image(image, color)

        self.dirty = 0
        self.visible = self.active and self.parent_active
        WoodenEngine.pygame.sprite.DirtySprite.__init__(self)
        self.menu.add_ui(self)

    def set_active(self, active):
        if self.active != active:
            self.active = active

            if self.visible != (self.active and self.parent_active):
                self.visible = self.active and self.parent_active
                if self.visible == 1:
                    self.dirty = 1

            for child in self.children:
                child.update_children(self.visible)

    def update_children(self, parent_active):
        if self.parent_active != parent_active:
            self.parent_active = parent_active

            if self.visible != (self.active and self.parent_active):
                self.visible = self.active and self.parent_active
                if self.visible == 1:
                    self.dirty = 1

            for child in self.children:
                child.update_children(self.visible)

    def edit_image(self, image=None, color=None):
        self.color = color
        if image:
            self.image = image
        else:
            self.image = WoodenEngine.pygame.Surface((self.rect.width, self.rect.height))
            if self.color:
                self.image.fill(self.color)
            else:
                self.image.fill((255, 0, 255))
            self.image.set_colorkey((255, 0, 255))

        self.dirty = 1


class Button(UI):
    def __init__(self, parent, image=None, pos=(0, 0), size=(100, 100), color=(255, 255, 255), left_func=None, middle_func=None, right_func=None):
        super().__init__(parent, image, pos, size, color)

        self.left_func = left_func
        self.middle_func = middle_func
        self.right_func = right_func

        self.parent.menu.buttons.append(self)

    def check_click(self, pos, mouse_button):
        if self.visible:
            if self.rect.collidepoint(pos):
                if mouse_button == 1 and self.left_func:
                    self.left_func()
                elif mouse_button == 2 and self.middle_func:
                    self.middle_func()
                elif self.right_func:
                    self.right_func()
                return True
        return False


class Menu(EmptyUI, WoodenEngine.pygame.sprite.DirtySprite):
    SPRITE_FOLDER = WoodenEngine.SPRITE_FOLDER
    BACKGROUND = None
    BUTTON = None

    @staticmethod
    def load():
        Menu.BACKGROUND = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(
            WoodenEngine.os.path.join(Menu.SPRITE_FOLDER, f"background.png")),
            CANVAS_SCALE,
            True).convert()
        Menu.BUTTON = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(
            WoodenEngine.os.path.join(Menu.SPRITE_FOLDER, f"button.png")),
            CANVAS_SCALE,
            True).convert()

    def __init__(self, layer=1):
        self.menu = self
        EmptyUI.__init__(self, (0, 0), (WoodenEngine.WIDTH, WoodenEngine.HEIGHT), layer=layer)
        self.active = False

        self.buttons = []

        self.all_ui = WoodenEngine.pygame.sprite.LayeredDirty()
        self.image = WoodenEngine.pygame.Surface((WoodenEngine.WIDTH, WoodenEngine.HEIGHT))
        self.image.fill((255, 0, 255))
        self.image.set_colorkey((255, 0, 255))
        WoodenEngine.pygame.sprite.DirtySprite.__init__(self, menus)

    def add_ui(self, ui):
        self.all_ui.add(ui)

    def escape_pressed(self):
        if self.active:
            self.set_active(False)
            return True
        return False

    def update(self):
        if self.active:
            self.all_ui.draw(self.image)


class ParameterMenu(Menu):
    @staticmethod
    def exit():
        WoodenEngine.RUNNING = False

    def __init__(self):
        super().__init__(10)
        _w = 350
        _h = 250
        w = _w * WoodenEngine.GLOBAL_SCALE * CANVAS_SCALE
        h = _h * WoodenEngine.GLOBAL_SCALE * CANVAS_SCALE

        self.background = UI(self, self.BACKGROUND, pos=(WoodenEngine.WIDTH/2-w/2, WoodenEngine.HEIGHT/2-h/2),
                                           size=(_w, _h), color=(40, 50, 60))
        self.exit_button = Button(self.background, self.BUTTON, pos=(w * 0.4, h * 0.4), size=(64, 32), color=(100, 100, 100), left_func=self.exit)
        self.default_font = WoodenEngine.pygame.font.SysFont(None, int(15 * WoodenEngine.GLOBAL_SCALE * CANVAS_SCALE))
        text = self.default_font.render("Выйти", True, (255, 255, 255))
        text_rect = text.get_rect()
        self.exit_button_text = UI(self.exit_button, image=text, pos=(self.exit_button.rect.width/2-text_rect.width/2, self.exit_button.rect.height/2-text_rect.height/2), size=(text_rect.width/WoodenEngine.GLOBAL_SCALE/CANVAS_SCALE, text_rect.height/WoodenEngine.GLOBAL_SCALE/CANVAS_SCALE))

    def escape_pressed(self):
        self.set_active(not self.active)


def start():
    Menu.load()
    global CANVAS, TOP_CANVAS, PARAMETERS
    CANVAS = WoodenEngine.pygame.Surface((WoodenEngine.WIDTH, WoodenEngine.HEIGHT))
    TOP_CANVAS = WoodenEngine.pygame.Surface((WoodenEngine.WIDTH, WoodenEngine.HEIGHT))
    PARAMETERS = ParameterMenu()


def update():
    menus.update()
    if WoodenEngine.click_keys.get("ESCAPE", False):
        for menu in menus:
            if menu != PARAMETERS:
                if menu.escape_pressed():
                    return
        PARAMETERS.escape_pressed()


def draw(screen):
    menus.draw(CANVAS)
    screen.blit(CANVAS, (0, 0))
    screen.blit(TOP_CANVAS, (0, 0))
