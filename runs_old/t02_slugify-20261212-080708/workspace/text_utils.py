def slugify(text):
    import re
    return re.sub(r'[^a-zA-Z0-9-]', '-', text).strip('-')

import unittest

class TestSlugify(unittest.TestCase):
    def test_slugify(self):
        self.assertEqual(slugify('Hello World!'), 'hello-world')
        self.assertEqual(slugify('Python 3.8'), 'python-3-8')
        self.assertEqual(slugify('  Leading and trailing spaces  '), 'leading-and-trailing-spaces')
        self.assertEqual(slugify('No special characters'), 'no-special-characters')
        self.assertEqual(slugify(''), '')

if __name__ == '__main__':
    unittest.main(argv=[''], exit=False)