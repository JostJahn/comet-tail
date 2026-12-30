import unittest
from model import measure,readrows
class TestModel(unittest.TestCase):
    def test_motion(self):
        r=measure(readrows('0;0;359\n60;1;360\n120;2;361'),1,1,400)
        self.assertIn('12.09',r)
        self.assertIn('6 h',r)
    def test_static(self):
        self.assertIn('Keine signifikante',measure([(i,0,0) for i in range(4)],1,1,400))
    def test_invalid(self):
        with self.assertRaises(ValueError):
            measure([(0,1,1)]*3,1,1,400)
