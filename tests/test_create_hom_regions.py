import gzip
import os
import tempfile
import unittest

from parascopy.create_hom_regions import create_hom_regions_bed

PMS2 = (
    'duplication\tchr7:5910849-5927044\tchr7:6797867-6814050:-\tix=0\n'
    'main\tchr7:5926230-5988496\t*\tname=PMS2\n'
    'region_group\tchr7:5926230-5988496\tchr7:6736201-6798681:-\tname=02-01\n'
)
STRC = (
    'main\tchr15:43558001-43650000\t*\tname=STRC\n'
    'duplication\tchr15:43558001-43650000\tchr15:43658001-43750000:+\tix=0\n'
)
NO_MAIN = 'duplication\tchr1:101-200\tchr1:301-400:+\tix=0\n'


class TestCreateHomRegions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.model_dir = os.path.join(tmp.name, 'model')
        self.bed = os.path.join(tmp.name, 'out.bed')
        os.mkdir(self.model_dir)

    def _write_model(self, name, content):
        with gzip.open(os.path.join(self.model_dir, name + '.gz'), 'wt') as out:
            out.write(content)

    def test_uses_main_region_of_every_model(self):
        self._write_model('STRC', STRC)
        self._write_model('PMS2', PMS2)
        create_hom_regions_bed([self.model_dir], self.bed)
        with open(self.bed) as inp:
            self.assertEqual(inp.read(), 'chr7\t5926229\t5988496\nchr15\t43558000\t43650000\n')

    def test_model_without_main_is_an_error(self):
        self._write_model('BROKEN', NO_MAIN)
        with self.assertRaisesRegex(ValueError, 'BROKEN'):
            create_hom_regions_bed([self.model_dir], self.bed)


if __name__ == '__main__':
    unittest.main()
