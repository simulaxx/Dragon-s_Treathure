import WoodenEngine


class Animation:
    def __init__(self, folder, name, sprite_count, duration, size, flags={}):
        self.folder = WoodenEngine.os.path.join(folder, name)
        self.sprite_count = sprite_count
        self.name = name
        self.duration = duration
        self.flags = flags
        self.is_animation = True

        self.sprites = []

        for i in range(sprite_count):
            sprite = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(WoodenEngine.os.path.join(self.folder, f"{name}_{i}.png")), w=size[0], h=size[1]).convert_alpha()
            self.sprites.append(sprite)


class StaticAnimation:
    def __init__(self, folder, name, size):
        self.folder = WoodenEngine.os.path.join(folder, name)
        self.name = name
        self.is_animation = False

        self.sprite = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(WoodenEngine.os.path.join(self.folder, f"{name}.png")), w=size[0], h=size[1]).convert_alpha()


class Animator:
    def __init__(self, game_object):
        self.gameObject = game_object
        self.gameObject.components.append(self)

        self.play_animation = False
        self.current_animation = 0
        self.time = 0
        self.speed = 1
        self.frames = 0

    def play(self, animation, speed=1):
        if self.current_animation == 0 or self.current_animation.name != animation.name:
            if animation.is_animation:
                self.current_animation = animation
                self.play_animation = True
                self.time = 0
                self.speed = speed
            else:
                self.current_animation = animation
                self.play_animation = False
                self.time = 0
                self.speed = 1
                self.gameObject.edit(self.current_animation.sprite)

    def reset(self):
        self.play_animation = False
        self.time = 0
        self.current_animation = 0

    def do_func(self, _flag):
        if _flag[1] == "self":
            _flag[0](self.gameObject)
        else:
            _flag[0](_flag[1])

    def update(self):
        if self.play_animation:
            self.time += WoodenEngine.deltaTime * self.speed
            _flags = self.current_animation.flags

            new_frame = int(self.time * self.current_animation.sprite_count // self.current_animation.duration)
            if self.frames < new_frame:
                for i in range(self.frames, new_frame):
                    if _flags.get(i, False):
                        self.do_func(_flags[i])

            if self.frames <= new_frame and _flags.get(new_frame, False):
                self.do_func(_flags[new_frame])

            self.frames = new_frame + 1

            if self.time >= self.current_animation.duration:
                self.time = 0
                self.frames = 0
                if _flags.get("end", False):
                    self.do_func(_flags["end"])
                return

            self.gameObject.edit(self.current_animation.sprites[new_frame])
