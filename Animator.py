<<<<<<< HEAD
=======
import Animator as Anim
>>>>>>> a7a2e3f38d5d99f929158bb25ff115d48f1725a3
import WoodenEngine


class Animation:
    def __init__(self, folder, name, sprite_count, duration, size, flags={}, suffix=""):
        self.base_folder = folder
        self.base_name = name
        self.sprite_count = sprite_count
        self.duration = duration
        self.size = size
        self.flags = flags
        self.is_animation = True
        self.suffix = suffix
        
        self.sprites = []
        self.load_sprites()

    def load_sprites(self):
        self.sprites = []
        current_name = self.base_name + self.suffix
        current_folder = WoodenEngine.os.path.join(self.base_folder, current_name)
        
        # If suffix version doesn't exist, fall back to base version
        if self.suffix and not WoodenEngine.os.path.exists(current_folder):
            current_name = self.base_name
            current_folder = WoodenEngine.os.path.join(self.base_folder, current_name)

        for i in range(self.sprite_count):
            path = WoodenEngine.os.path.join(current_folder, f"{current_name}_{i}.png")
            sprite = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(path), w=self.size[0], h=self.size[1]).convert_alpha()
            self.sprites.append(sprite)
            
    def update_suffix(self, new_suffix):
        if self.suffix != new_suffix:
            self.suffix = new_suffix
            self.load_sprites()

    @property
    def name(self):
        return self.base_name + self.suffix


class StaticAnimation:
    def __init__(self, folder, name, size, suffix=""):
        self.base_folder = folder
        self.base_name = name
        self.size = size
        self.is_animation = False
        self.suffix = suffix
        
        self.sprite = None
        self.load_sprite()

    def load_sprite(self):
        current_name = self.base_name + self.suffix
        current_folder = WoodenEngine.os.path.join(self.base_folder, current_name)
        
        if self.suffix and not WoodenEngine.os.path.exists(current_folder):
            current_name = self.base_name
            current_folder = WoodenEngine.os.path.join(self.base_folder, current_name)
            
        path = WoodenEngine.os.path.join(current_folder, f"{current_name}.png")
        self.sprite = WoodenEngine.rescale_image(WoodenEngine.pygame.image.load(path), w=self.size[0], h=self.size[1]).convert_alpha()

    def update_suffix(self, new_suffix):
        if self.suffix != new_suffix:
            self.suffix = new_suffix
            self.load_sprite()

    @property
    def name(self):
        return self.base_name + self.suffix


class Animator:
    def __init__(self, game_object):
        self.gameObject = game_object
        self.gameObject.components.append(self)

        self.play_animation = False
        self.current_animation = 0
        self.time = 0
        self.speed = 1
        self.frames = 0
        self.suffix = ""

    def set_suffix(self, suffix):
        if self.suffix != suffix:
            self.suffix = suffix
            # Update all animations registered to this animator if they support it
            # Note: We rely on the play() call to refresh the current animation's frames
            # but we can force a reload of the current one if it exists.
            if self.current_animation != 0:
                self.current_animation.update_suffix(suffix)
                if not self.play_animation:
                    self.gameObject.edit(self.current_animation.sprite)

    def play(self, animation, speed=1):
        # Ensure the animation matches the animator's current suffix state
        if hasattr(animation, 'update_suffix'):
            animation.update_suffix(self.suffix)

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
