import ctypes
import Creatures
import WoodenEngine
import CanvasManager
import InventoryManager
import MapGenerator

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except AttributeError:
    pass
WoodenEngine.pygame.init()

info = WoodenEngine.pygame.display.Info()
screen = WoodenEngine.pygame.display.set_mode((info.current_w, info.current_h), WoodenEngine.pygame.FULLSCREEN, vsync=1)
WoodenEngine.pygame.display.set_caption("WoodenGear :)")

WoodenEngine.WIDTH = info.current_w
WoodenEngine.HEIGHT = info.current_h

clock = WoodenEngine.pygame.time.Clock()
running = True

WoodenEngine.start()
InventoryManager.start()
CanvasManager.start()
Creatures.start()
MapGenerator.start()

WoodenEngine.LAYERS["Background"].set_colorkey((255, 0, 255))
WoodenEngine.LAYERS["Top"].set_colorkey((255, 0, 255))
if WoodenEngine.HIT_BOXES:
    WoodenEngine.LAYERS["Hit_boxes"].set_colorkey((255, 0, 255))
CanvasManager.CANVAS.set_colorkey((255, 0, 255))
CanvasManager.TOP_CANVAS.set_colorkey((255, 0, 255))
click_buttons = {}
WoodenEngine.click_keys = click_buttons

while WoodenEngine.RUNNING:
    click_buttons.clear()
    for event in WoodenEngine.pygame.event.get():
        if event.type == WoodenEngine.pygame.QUIT:
            WoodenEngine.RUNNING = False
        elif event.type == WoodenEngine.pygame.MOUSEBUTTONDOWN:
            if event.button == 4:
                InventoryManager.prev_hot_slot()
            elif event.button == 5:
                InventoryManager.next_hot_slot()
            else:
                is_button = False
                for menu in CanvasManager.menus:
                    if menu.active:
                        _buttons = menu.buttons
                        for button in _buttons:
                            if button.check_click(event.pos, event.button):
                                is_button = True
                                break
                if not is_button:
                    if event.button == 1:
                        click_buttons["MOUSE_LEFT"] = event.pos
                    if event.button == 3:
                        click_buttons["MOUSE_RIGHT"] = event.pos

        elif event.type == WoodenEngine.pygame.KEYDOWN:
            if event.key == WoodenEngine.pygame.K_TAB:
                click_buttons["TAB"] = True
            elif event.key == WoodenEngine.pygame.K_ESCAPE:
                click_buttons["ESCAPE"] = True
            elif event.key == WoodenEngine.pygame.K_q:
                click_buttons["Q"] = True
            elif event.key == WoodenEngine.pygame.K_e:
                click_buttons["E"] = True

    keys = WoodenEngine.pygame.key.get_pressed()
    WoodenEngine.pressed_keys = keys

    screen.fill("black")

    WoodenEngine.LAYERS["Background"].fill((255, 0, 255))
    WoodenEngine.LAYERS["Top"].fill((255, 0, 255))
    if WoodenEngine.HIT_BOXES:
        WoodenEngine.LAYERS["Hit_boxes"].fill((255, 0, 255))
    CanvasManager.CANVAS.fill((255, 0, 255))
    CanvasManager.TOP_CANVAS.fill((255, 0, 255))

    WoodenEngine.CAMERA.update_shake()
    WoodenEngine.CAMERA.updated = False
    WoodenEngine.PLAYER.update()
    WoodenEngine.update()
    MapGenerator.update()
    InventoryManager.update()
    CanvasManager.update()
    WoodenEngine.CAMERA.update()

    WoodenEngine.draw(screen)
    CanvasManager.draw(screen)

    WoodenEngine.pygame.display.flip()

    WoodenEngine.deltaTime = clock.tick(WoodenEngine.FPS) / 1000

WoodenEngine.pygame.quit()
