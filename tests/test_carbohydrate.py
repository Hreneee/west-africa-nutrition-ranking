"""Regression check: preserve source available carbohydrate independently of fiber."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import pipeline
from config import AVAILABLE_CARBS_SOURCE_COLUMN, NET_CARBS_COLUMN, FIBER_COLUMN

class CarbohydrateTest(unittest.TestCase):
    def test_available_carbohydrate_is_not_reduced_by_fiber(self):
        raw = pd.DataFrame({"Code": ["01_001", "01_002", "01_003"],
            "Food name in English": ["A", "B", "C"],
            AVAILABLE_CARBS_SOURCE_COLUMN: ["[12.5]", 3.0, 7.0],
            FIBER_COLUMN: [4.0, 9.0, None]})
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            with patch.object(pipeline.pd, "read_excel", return_value=raw), \
                 patch.object(pipeline, "ensure_dirs"), \
                 patch.object(pipeline, "OUTPUT_DIR", folder), \
                 patch.dict(pipeline.OUTPUT_FILES, {"base": folder / "base.csv"}):
                result = pipeline.clean_base()
        self.assertEqual(result[NET_CARBS_COLUMN].tolist(), [12.5, 3.0, 7.0])
        self.assertNotIn(AVAILABLE_CARBS_SOURCE_COLUMN, result.columns)
        self.assertTrue(pd.isna(result.loc[2, FIBER_COLUMN]))

if __name__ == "__main__":
    unittest.main()
