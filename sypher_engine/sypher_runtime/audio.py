from sypher_core.ecs import Component
from sypher_scripting.api import Debug

class AudioSource(Component):
    defaults = dict(clip_guid='',volume=.5,loop=False,play_on_awake=False)
    _sound = None
    def play(self):
        from sypher_scripting.api import engine
        if not engine.enabled('Audio'):
            return
        try:
            from pygame import mixer
            if not mixer.get_init():
                mixer.init()
            self.stop()
            self._sound = mixer.Sound(str(engine.db.resolve(self.clip_guid)))
            self._sound.set_volume(self.volume)
            self._sound.play(-1 if self.loop else 0)
        except Exception as exc:
            Debug.log_warning(exc)
    def stop(self):
        if self._sound:
            self._sound.stop()
