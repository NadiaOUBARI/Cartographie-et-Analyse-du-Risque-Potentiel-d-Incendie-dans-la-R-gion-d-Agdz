# test_features.py
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.prediction.feature_engineering import load_and_prepare_training_data

df = load_and_prepare_training_data()
print("✅ تم بنجاح. عدد الصفوف:", len(df))
print("أسماء الأعمدة:", list(df.columns))