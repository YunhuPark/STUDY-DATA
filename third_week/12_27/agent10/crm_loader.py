import pandas as pd
import numpy as np
from numbers import Integral


class CRMResultLoader:
    """
    CRM 결과 CSV 로더
    """

    def __init__(self, csv_path: str):
        self.df = pd.read_csv(csv_path)

        required_cols = {"persona_id", "score"}
        missing = required_cols - set(self.df.columns)
        if missing:
            raise ValueError(f"CRM CSV 필수 컬럼 누락: {missing}")

        # Reject corrupt ranking inputs rather than silently selecting them.
        scores = pd.to_numeric(self.df["score"], errors="coerce")
        if pd.api.types.is_bool_dtype(scores) or not np.isfinite(scores).all():
            raise ValueError("CRM score must be finite and numeric")
        if self.df["persona_id"].isna().any() or self.df["persona_id"].astype(str).str.strip().eq("").any():
            raise ValueError("CRM persona_id must not be empty")
        self.df["score"] = scores

    def load_crm_results(self, persona_id: str, topk: int):
        if isinstance(topk, bool) or not isinstance(topk, Integral) or topk < 0:
            raise ValueError("topk must be a non-negative integer")
        sub = self.df[self.df["persona_id"] == persona_id]
        return (
            sub.sort_values("score", ascending=False, kind="stable")
               .head(topk)
               .to_dict("records")
        )