import os
import pandas as pd
from typing import Dict, Any, Tuple
from app.core.config import settings
from app.ml.pipeline import load_raw_dataset, clean_dataset, engineer_features, profile_dataset

class DataService:
    _instance = None

    def __init__(self):
        self._df_raw = None
        self._df_clean = None
        self._df_engineered = None
        self._profile = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = DataService()
        return cls._instance

    def reload_data(self) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        df_raw = load_raw_dataset(settings.DATA_PATH)
        df_clean = clean_dataset(df_raw)
        df_engineered = engineer_features(df_clean)
        profile = profile_dataset(df_raw, df_clean)

        self._df_raw = df_raw
        self._df_clean = df_clean
        self._df_engineered = df_engineered
        self._profile = profile
        return self._df_engineered, self._profile

    def get_data(self) -> pd.DataFrame:
        return self.get_df_engineered()

    def get_df_engineered(self) -> pd.DataFrame:
        if self._df_engineered is None:
            self.reload_data()
        return self._df_engineered

    def get_profile(self) -> Dict[str, Any]:
        if self._profile is None:
            self.reload_data()
        return self._profile


data_service = DataService.get_instance()
