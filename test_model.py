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
import dynamics as d
class TestDynamics(unittest.TestCase):
    def test_wind(self):
        self.assertAlmostEqual(d.wind_path(10,380,100,(400,0,0),(20,0,0),(1,0,0)),3800)
        self.assertAlmostEqual(d.wind_path(10,0,100,(400,0,0),(20,0,0),(0,1,0)),0)
    def test_jet(self):
        self.assertAlmostEqual(d.spiral(15,5,10,1)[0],5)
    def test_recurrence(self):
        r=list(d.recurrence([0,5,10],[[0,1],[1,0],[0,1]],[5,10,20],1))
        self.assertAlmostEqual(r[1][2],1)
        self.assertAlmostEqual(r[0][2],-1)
        self.assertIsNone(r[2][2])
