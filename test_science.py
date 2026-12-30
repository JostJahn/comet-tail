import unittest,tempfile
from pathlib import Path
import numpy as np
from astropy.io import fits
from science import load_frame,analyze,model
class ScienceTest(unittest.TestCase):
 def test_chain(self):
  with tempfile.TemporaryDirectory() as tmp:
   d=Path(tmp)
   y,x=np.indices((400,400))
   h=fits.Header()
   h['EXPTIME']=10
   h['FILTER']='L'
   paths=[]
   for i in range(5):
    h['DATE-OBS']=f'2025-01-01T00:0{i}:00'
    a=40000+15000*np.exp(-((x-200-i)**2+(y-200)**2)/150)+300*(x>200+i)
    p=d/f'{i}.fits'
    fits.writeto(p,a.astype('uint16'),h)
    paths.append(p)
    np.testing.assert_array_equal(load_frame(p)[0],fits.getdata(p))
   dark=d/'dark.fit'
   flat=d/'flat.fit'
   fits.writeto(dark,np.full(x.shape,100,dtype='uint16'),h)
   fits.writeto(flat,np.full(x.shape,8000,dtype='uint16'),h)
   text,rows=analyze(paths[::-1],(200,200),[dark,flat],(1/30,1),lambda *a:None)
   self.assertIn('3 Paare',text)
   self.assertEqual(rows[0][0],'2025-01-01T00:00:05')
   self.assertEqual(rows[-1][1],204)
   with self.assertRaises(ValueError):analyze(paths*2,(200,200),[],(),print)
 def test_vectors(self):
  self.assertIn('3800.00',model('10 380 100 400 0 0 20 0 0 1 0 0 8 0.5 500'))
class KnotTest(unittest.TestCase):
 def test_detection_and_noise(self):
  from injection import synthetic
  m,_=synthetic(True)
  self.assertTrue(m['strong'])
  self.assertLess(abs(m['speed']-60),3)
  m,_=synthetic(False)
  self.assertFalse(m['strong'])
