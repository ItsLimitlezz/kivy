# runs gif_app.py for three seconds and counts how often the picture changes
import runpy
from kivy.app import App
from kivy.clock import Clock
n = [0]
def start(dt):
    App.get_running_app().root.bind(texture=lambda *a: n.__setitem__(0, n[0] + 1))
    Clock.schedule_once(stop, 3)
def stop(dt):
    print('the picture changed', n[0], 'times in 3 seconds'); App.get_running_app().stop()
Clock.schedule_once(start, 0.5)
runpy.run_path('gif_app.py', run_name='__main__')
