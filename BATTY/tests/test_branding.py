import unittest
from app_config import load_branding

class BrandingTests(unittest.TestCase):
    def test_defaults(self):
        cfg=load_branding()
        self.assertTrue(cfg["app_name"])
        self.assertTrue(cfg["accent_color"].startswith("#"))
        self.assertTrue(cfg["data_folder"])

if __name__ == "__main__":
    unittest.main()
