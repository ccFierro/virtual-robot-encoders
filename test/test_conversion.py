import unittest

from virtual_robot_encoders.encoders import convert_ticks


class ConversionTests(unittest.TestCase):
    def test_output_resolution_and_direction(self):
        self.assertEqual(convert_ticks((2048, -1024), 4096, 1024, (1, -1)),
                         (512, 256))
