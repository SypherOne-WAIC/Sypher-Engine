import unittest,tempfile
from pathlib import Path
from sypher_core.ecs import Scene,Prefab
from sypher_core.serialization import encode,decode
from sypher_core.tags_layers import LayerMask
from sypher_runtime.demo_builder import create_project
from sypher_runtime.engine_loop import Engine
from sypher_scripting.api import Input,V,Physics2D
from sypher_editor.build_window import export

class EngineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = create_project(Path(self.tmp.name)/'Test',True)
        self.e = Engine(self.root)
        self.addCleanup(self.e.stop)
    def test_meta(self):
        paths = self.e.db.paths.copy()
        self.e.db.scan()
        self.assertEqual(paths,self.e.db.paths)
        self.assertTrue(all(Path(str(p)+'.meta').exists() for p in paths.values()))
    def test_serialization(self):
        rows = encode(self.e.scene.objects)
        other = decode(rows)
        self.assertEqual(rows,encode(other.objects))
        self.assertEqual(other.find('Score').parent.name,'Canvas')
        clone = Prefab(other.find('Canvas')).spawn(other)
        self.assertEqual(clone.children[0].parent,clone)
        self.assertNotEqual(clone.guid,other.find('Canvas').guid)
    def test_mask(self):
        self.assertEqual(LayerMask.get_mask(31,'Ground'),0x80000002)
        with self.assertRaises(ValueError):
            LayerMask.get_mask(32)
    def test_raycast(self):
        self.e.play()
        for cast in (lambda mask:Physics2D.raycast(V(500,0),V(0,-1),300,mask),lambda mask:Physics2D.box_cast(V(500,0),V(8,8),V(0,-1),300,mask)):
            self.assertIsNotNone(cast(2))
            self.assertIsNone(cast(4))
    def test_lifecycle(self):
        e = self.e
        rows = encode(e.scene.objects)
        e.play()
        p = e.scene.find('Player')
        Input.held.add('d')
        for i in range(30):
            e.tick(True)
        self.assertGreater(p.transform.position.x,-320)
        self.assertTrue(hasattr(p.get('Script')._instance,'camera'))
        e.stop()
        self.assertEqual(rows,encode(e.scene.objects))
    def test_entity_io(self):
        source = self.e.source
        door = self.e.scene.find('Door')
        source.schedule('Door','ToggleActive',delay=.2)
        source.tick(.1)
        self.assertTrue(door.active_self)
        source.tick(.11)
        self.assertFalse(door.active_self)
    def test_zone_pickup_door_restart(self):
        from unittest.mock import patch
        with patch('sypher_runtime.audio.AudioSource.play') as sound:
            e = self.e
            e.play()
            player = e.scene.find('Player')
            player.transform.position = V(420,-149)
            e.tick(True)
            Input.down.add('e')
            e.tick(True)
            self.assertTrue(any(o.is_clone and o.compare_tag('Pickup') for o in e.scene.objects))
            player.transform.position = V(420,-80)
            e.tick(True)
            self.assertEqual(e.scene.find('Score').get('UIText').text,'Orbs: 1')
            player.transform.position = V(720,-150)
            for _ in range(55):
                e.tick(True)
            self.assertEqual(e.scene.find('Door').transform.position.y,205)
            self.assertGreaterEqual(sound.call_count,2)
            e.source.emit(e.scene.find('Restart'),'OnPressed')
            e.tick(True)
            e.tick(True)
            self.assertEqual(e.scene.find('Score').get('UIText').text,'Orbs: 0')

    def test_export(self):
        out = Path(self.tmp.name)/'out'
        export(self.e,out,self.e.config['scene'],False)
        self.assertTrue((out/'Test/run_game.sh').exists())
        self.assertTrue(Engine(out/'Test/data').scene.find('Main Camera'))

if __name__=='__main__':
    unittest.main()
