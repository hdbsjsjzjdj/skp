import unittest
from main import classify

class TestService(unittest.TestCase):
    def test_technical(self):
        self.assertEqual(classify('Ошибка игры'),'technical')
    def test_other(self):
        self.assertEqual(classify('Привет'),'other')

if __name__ == '__main__':
    unittest.main()
