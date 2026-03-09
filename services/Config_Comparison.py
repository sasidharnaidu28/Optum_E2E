import os
import sys
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

# Ensure project root is on sys.path so the sibling `api/` package is importable
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from api.Config_api_client import HealthcareConfigAPIClient


class ConfigComparison:
    CLIENT_COLUMN_MAPPING = {
        "SF_id":                   "SF_id",
        "client_id":               "client_id",
        "legal_name":              "legal_name",
        "name":                    "name",
        "tof_client_name":         "tof_client_name",
        "survey_reset_date":       "survey_reset_date",
        "survey_type":             "survey_type",
        "logo":                    "logo",
        "slug":                    "slug",
        "program_Name":            "program_Name",
        "program_Overview":        "program_Overview",
        "program_Cover_Image":     "program_Cover_Image",
        "custom_Helpline":         "custom_Helpline",
        "cobranding":              "cobranding",
        "registration_Help_Text":  "registration_Help_Text",
        "whitelabeling":           "whitelabeling",
        "text_And_Icon_Color":     "emphasized_text_color",
        "button_Background_Color": "button_color",
        "header_Background_Color": "header_color",
        "hasCustomSubdomain":      "has_custom_subdomain",
    }

    # Fields that exist only in the Config extract
    CONFIG_ONLY_FIELDS = ["branded_Login_Page"]

    # ── Affiliation sheet mapping ─────────────────────────────────────────────
    AFFILIATION_COLUMN_MAPPING = {
        "SF_id":                    "SF_id",
        "name":                     "affiliation_name",
        "external_affiliation_id":  "external_affiliation_id",
        "partner":                  "partner",
        "employer_name":            "employer_name",
        "relationship_status":      "relationship_status",
        "employer_rewards_feature": "employer_rewards_feature",
        "offers_feature":           "offers_feature",
        "sweepstakes_feature":      "sweepstakes_feature",
        "private_sweepstakes_feature": "private_sweepstakes_feature",
        "auctions_feature":         "auctions_feature",
        "donations_feature":        "donations_feature",
        "private_donations_feature":"private_donations_feature",
        "program_Name":             "program_Name",
        "program_overview":         "program_Overview",
    }

    # Fields present in Config Affiliation sheet but not in SF
    AFFILIATION_CONFIG_ONLY_FIELDS = [
        "affiliation_id",
        "gift_cards_feature",
        "points_earning_feature",
        "kaiser_feature",
    ]

    # ── Plan sheet mapping ───────────────────────────────────────────────
    PLAN_COLUMN_MAPPING = {
        "SF_id":                   "SF_id",
        "plan_name":               "plan_name",
        "affiliations":            "external_affiliation_id",
        "plan_start_date":         "plan_start_date",
        "plan_end_date":           "plan_end_date",
        "reward_earning_start_date": "reward_earning_start_date",
        "reward_earning_end_date": "reward_earning_end_date",
        "reward_max_cap":          "reward_max_cap",
        "primary_reward_title":    "primary_reward_title",
        "bonus_reward_max_cap":    "bonus_reward_max_cap",
        "bonus_reward_title":      "bonus_reward_title",
        "alternate_reward_title":  "alternate_reward_title",
        "choice_rewards":          "choice_rewards",
        "activity_runout":         "activity_runout",
        "gift_card_runout":        "gift_card_runout",
    }

    # Fields present in Config Plan sheet but not in SF
    PLAN_CONFIG_ONLY_FIELDS = [
        "plan_id",
        "choice_rewards_feature",
    ]

    # SF-only Plan fields (present in SF but not in Config)
    PLAN_SF_ONLY_FIELDS = [
        "override_reward_title",
        "bonus_override_reward_title",
        "alternate_override_reward_title",
    ]

    # ── Activities sheet mapping (top-level parent activities only) ───────────
    # SF column name  →  Config column name
    ACTIVITY_COLUMN_MAPPING = {
        # identifiers
        "SF_id":                    "SF_id",
        "external_affiliation_id":  "external_affiliation_id",
        "external_activity_id":     "external_activity_id",
        # schedule
        "start_date":               "start_date",
        "end_date":                 "end_date",
        # reward
        "reward_amount":            "reward_amount",
        # behaviour flags
        "is_hidden_activity":       "is_hidden_activity",
        "is_bonus_activity":        "is_bonus_activity",
        "is_alternative":           "is_alternative",
        # thresholds
        "subactivity_threshold":    "subactivity_threshold",
        "counter":                  "counter",
        "slices":                   "slices",
        "repeat":                   "repeat",
        "frequency":                "frequency",
        "has_custom_content":       "has_custom_content",
        # bounds  (SF uses Title-Case, Config uses snake_case)
        "Lower_Bound_Qualifier":    "lower_bound_target_qualifier",
        "Lower_Bound_Value":        "lower_bound_target_value",
        "Upper_Bound_Qualifier":    "upper_bound_target_qualifier",
        "Upper_Bound_Value":        "upper_bound_target_value",
        "Has_Improvement":          "has_improvement_target",
        "Improvement_Qualifier":    "improvement_target_qualifier",
        "Improvement_Value":        "improvement_target_value",
        # custom content (merged from SF Custom Activities sheet)
        "card_title":               "card_title",
        "card_description":         "card_description",
        "card_cta1_name":           "card_cta1_name",
        "card_cta1_type":           "card_cta1_type",
        "card_cta1_value":          "card_cta1_value",
        "card_cta2_name":           "card_cta2_name",
        "card_cta2_type":           "card_cta2_type",
        "card_cta2_value":          "card_cta2_value",
        "details_view_description": "details_view_description",
        "details_view_cta1_name":   "details_view_cta1_name",
        "details_view_cta1_type":   "details_view_cta1_type",
        "details_view_cta1_value":  "details_view_cta1_value",
        "details_view_cta2_name":   "details_view_cta2_name",
        "details_view_cta2_type":   "details_view_cta2_type",
        "details_view_cta2_value":  "details_view_cta2_value",
        "Icon":                     "Icon",
        "attestation_content":      "attestation_content",
        "external_url":             "external_url",
        "external_url_text":        "external_url_text",
    }

    # Fields present in Config Activities but not in SF
    ACTIVITY_CONFIG_ONLY_FIELDS = [
        "allocation_type",
        "award_type",
        "award_media",
        "activity_type",
        "behavioral_event_id",
        "promotion_id",
        "target_rule_id",
        "is_gate_kept_activity",
        "subactivity_count",
    ]

    def __init__(self, sf_filename: str, extract_folder: str = None):
        """Load both extract files.

        Args:
            sf_filename:    Name of the Salesforce extract file (e.g.
                            ``Modivcare_SF_2025-09-30T09_46_57.410Z_v2.xlsx``).
            extract_folder: Path to the Extract directory.  Defaults to the
                            ``Extract/`` folder one level above this file.
        """
        if extract_folder is None:
            extract_folder = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "Extract",
            )
        self.extract_folder = extract_folder
        self.sf_filename    = sf_filename
        self._load_data()

    def _load_data(self):
        """Load both extract files.

        SF file path comes from ``self.sf_filename``.
        The Config extract is downloaded fresh from the API using the
        ``client_id`` read directly from the SF client sheet.
        """
        # ── SF file: exact filename match ─────────────────────────────────────
        sf_path = os.path.join(self.extract_folder, self.sf_filename)
        if not os.path.isfile(sf_path):
            print(f"{self.sf_filename} SalesForce Extract is not available")
            raise FileNotFoundError(
                f"{self.sf_filename} SalesForce Extract is not available"
            )
        self.sf_file = sf_path

        # ── Read client sheet now so we can extract client_id for the API call ─
        # Use converters to preserve leading zeros (e.g. 0932272)
        self.df_sf = pd.read_excel(
            self.sf_file, sheet_name=0,
            converters={"client_id": str},
        )
        client_id = self.df_sf["client_id"].iloc[0].strip()
        print(f"[Config API] Using client_id from SF extract: {client_id}")

        # ── Download fresh Config extract via API ─────────────────────────────
        load_dotenv()
        api_key    = os.getenv("CAP_API_KEY")
        api_secret = os.getenv("CAP_API_SECRET")
        org_id     = os.getenv("CAP_ORG_ID")
        plan_start = os.getenv("CAP_PLAN_START_DATE")

        if not all([api_key, api_secret, org_id, plan_start]):
            raise EnvironmentError(
                "Missing one or more required env vars: "
                "CAP_API_KEY, CAP_API_SECRET, CAP_ORG_ID, CAP_PLAN_START_DATE"
            )

        api_client = HealthcareConfigAPIClient.from_credentials(
            key    = api_key,
            secret = api_secret,
            org_id = org_id,
        )
        cfg_path = api_client.download_config_extract(
            client_id       = client_id,
            plan_start_date = plan_start,
            save_dir        = self.extract_folder,
        )
        self.cfg_file = cfg_path

        # ── Config client sheet (sheet 0 already downloaded) ─────────────────
        # Use converters to preserve leading zeros on client_id (e.g. 0932272)
        self.df_config = pd.read_excel(
            self.cfg_file, sheet_name=0,
            converters={"client_id": str},
        )

        self.df_sf_aff     = pd.read_excel(self.sf_file,  sheet_name=1)
        self.df_config_aff = pd.read_excel(self.cfg_file, sheet_name=1)

        self.df_sf_plan     = pd.read_excel(self.sf_file,  sheet_name=2)
        self.df_config_plan = pd.read_excel(self.cfg_file, sheet_name=2)

        # Activities: SF sheet 3, SF Custom Activities sheet 4, Config sheet 3
        df_sf_act_raw    = pd.read_excel(self.sf_file, sheet_name=3)
        df_sf_custom     = pd.read_excel(self.sf_file, sheet_name=4)
        df_cfg_act_raw   = pd.read_excel(self.cfg_file, sheet_name=3)

        # ── SF side: keep only parent-level rows (no parent_activity_id) ──────
        df_sf_parents = df_sf_act_raw[
            df_sf_act_raw["parent_activity_id"].isna()
        ].copy()

        # Merge in custom content from the Custom Activities sheet
        self.df_sf_act = pd.merge(
            df_sf_parents,
            df_sf_custom,
            on="external_activity_id",
            how="left",
            suffixes=("", "_custom"),
        )

        # ── Config side: deduplicate by SF_id to get one row per parent ────────
        self.df_config_act = df_cfg_act_raw.drop_duplicates(
            subset=["SF_id"], keep="first"
        ).copy()

    # ── helpers ──────────────────────────────────────────────────────────────

    @staticmethod
    def _normalise(value) -> str | None:
        """Return a stripped string or None for NaN/None values."""
        if value is None:
            return None
        try:
            if pd.isna(value):
                return None
        except (TypeError, ValueError):
            pass
        return str(value).strip()

    # ── core validation ───────────────────────────────────────────────────────

    def validate_client_sheet(self) -> pd.DataFrame:
        """Compare the client sheet row-by-row between SF and Config extracts.

        Returns:
            DataFrame with columns:
                SF_id, SF_Column, Config_Column, SF_Value, Config_Value, Match
        """
        results = []

        for sf_col, cfg_col in self.CLIENT_COLUMN_MAPPING.items():
            for _, sf_row in self.df_sf.iterrows():
                sf_id = sf_row["SF_id"]
                cfg_row = self.df_config[self.df_config["SF_id"] == sf_id]

                sf_val  = sf_row.get(sf_col, None)
                cfg_val = cfg_row[cfg_col].values[0] if not cfg_row.empty else None

                sf_norm  = self._normalise(sf_val)
                cfg_norm = self._normalise(cfg_val)
                match    = sf_norm == cfg_norm

                results.append({
                    "SF_id":         sf_id,
                    "SF_Column":     sf_col,
                    "Config_Column": cfg_col,
                    "SF_Value":      sf_val,
                    "Config_Value":  cfg_val,
                    "Match":         "✅ Match" if match else "❌ Mismatch",
                })

        # Append Config-only fields
        for cfg_col in self.CONFIG_ONLY_FIELDS:
            for _, cfg_row in self.df_config.iterrows():
                results.append({
                    "SF_id":         cfg_row["SF_id"],
                    "SF_Column":     "N/A (Config only)",
                    "Config_Column": cfg_col,
                    "SF_Value":      None,
                    "Config_Value":  cfg_row.get(cfg_col, None),
                    "Match":         "ℹ️ Config Only",
                })

        self.df_comparison = pd.DataFrame(results)
        self.df_comparison["Config_Cell"] = self.df_comparison.apply(
            lambda r: self._get_config_cell(self.df_config, r["SF_id"], r["Config_Column"]),
            axis=1,
        )
        return self.df_comparison

    def get_mismatches(self) -> pd.DataFrame:
        """Return only the rows where SF and Config values differ (client sheet)."""
        if not hasattr(self, "df_comparison"):
            self.validate_client_sheet()
        return self.df_comparison[self.df_comparison["Match"] == "❌ Mismatch"].reset_index(drop=True)

    # ── Affiliation sheet validation ──────────────────────────────────────────

    def validate_affiliation_sheet(self) -> pd.DataFrame:
        """Compare the affiliation sheet row-by-row between SF and Config extracts.

        Returns:
            DataFrame with columns:
                SF_id, SF_Column, Config_Column, SF_Value, Config_Value, Match
        """
        results = []

        for sf_col, cfg_col in self.AFFILIATION_COLUMN_MAPPING.items():
            for _, sf_row in self.df_sf_aff.iterrows():
                sf_id   = sf_row["SF_id"]
                cfg_row = self.df_config_aff[self.df_config_aff["SF_id"] == sf_id]

                sf_val  = sf_row.get(sf_col, None)
                cfg_val = cfg_row[cfg_col].values[0] if not cfg_row.empty else None

                sf_norm  = self._normalise(sf_val)
                cfg_norm = self._normalise(cfg_val)
                match    = sf_norm == cfg_norm

                results.append({
                    "SF_id":         sf_id,
                    "SF_Column":     sf_col,
                    "Config_Column": cfg_col,
                    "SF_Value":      sf_val,
                    "Config_Value":  cfg_val,
                    "Match":         "✅ Match" if match else "❌ Mismatch",
                })

        # Append Config-only fields
        for cfg_col in self.AFFILIATION_CONFIG_ONLY_FIELDS:
            for _, cfg_row in self.df_config_aff.iterrows():
                results.append({
                    "SF_id":         cfg_row["SF_id"],
                    "SF_Column":     "N/A (Config only)",
                    "Config_Column": cfg_col,
                    "SF_Value":      None,
                    "Config_Value":  cfg_row.get(cfg_col, None),
                    "Match":         "ℹ️ Config Only",
                })

        self.df_aff_comparison = pd.DataFrame(results)
        self.df_aff_comparison["Config_Cell"] = self.df_aff_comparison.apply(
            lambda r: self._get_config_cell(self.df_config_aff, r["SF_id"], r["Config_Column"]),
            axis=1,
        )
        return self.df_aff_comparison

    def get_affiliation_mismatches(self) -> pd.DataFrame:
        """Return only the rows where SF and Config affiliation values differ."""
        if not hasattr(self, "df_aff_comparison"):
            self.validate_affiliation_sheet()
        return self.df_aff_comparison[self.df_aff_comparison["Match"] == "❌ Mismatch"].reset_index(drop=True)

    # ── Plan sheet validation ─────────────────────────────────────────────────

    def validate_plan_sheet(self) -> pd.DataFrame:
        """Compare the plan sheet row-by-row between SF and Config extracts.

        Returns:
            DataFrame with columns:
                SF_id, SF_Column, Config_Column, SF_Value, Config_Value, Match
        """
        results = []

        for sf_col, cfg_col in self.PLAN_COLUMN_MAPPING.items():
            for _, sf_row in self.df_sf_plan.iterrows():
                sf_id   = sf_row["SF_id"]
                cfg_row = self.df_config_plan[self.df_config_plan["SF_id"] == sf_id]

                sf_val  = sf_row.get(sf_col, None)
                cfg_val = cfg_row[cfg_col].values[0] if not cfg_row.empty else None

                sf_norm  = self._normalise(sf_val)
                cfg_norm = self._normalise(cfg_val)
                match    = sf_norm == cfg_norm

                results.append({
                    "SF_id":         sf_id,
                    "SF_Column":     sf_col,
                    "Config_Column": cfg_col,
                    "SF_Value":      sf_val,
                    "Config_Value":  cfg_val,
                    "Match":         "✅ Match" if match else "❌ Mismatch",
                })

        # Config-only fields
        for cfg_col in self.PLAN_CONFIG_ONLY_FIELDS:
            for _, cfg_row in self.df_config_plan.iterrows():
                results.append({
                    "SF_id":         cfg_row["SF_id"],
                    "SF_Column":     "N/A (Config only)",
                    "Config_Column": cfg_col,
                    "SF_Value":      None,
                    "Config_Value":  cfg_row.get(cfg_col, None),
                    "Match":         "ℹ️ Config Only",
                })

        # SF-only fields
        for sf_col in self.PLAN_SF_ONLY_FIELDS:
            for _, sf_row in self.df_sf_plan.iterrows():
                results.append({
                    "SF_id":         sf_row["SF_id"],
                    "SF_Column":     sf_col,
                    "Config_Column": "N/A (SF only)",
                    "SF_Value":      sf_row.get(sf_col, None),
                    "Config_Value":  None,
                    "Match":         "ℹ️ SF Only",
                })

        # Extra Config plan rows that have no matching SF counterpart
        # (SF_id is NaN or not present in the SF plan sheet)
        sf_plan_ids = set(self.df_sf_plan["SF_id"].dropna().astype(str))
        for _, cfg_row in self.df_config_plan.iterrows():
            row_sf_id = cfg_row.get("SF_id", None)
            if pd.isna(row_sf_id) or str(row_sf_id) not in sf_plan_ids:
                for cfg_col in self.PLAN_COLUMN_MAPPING.values():
                    if cfg_col not in self.df_config_plan.columns:
                        continue
                    results.append({
                        "SF_id":         row_sf_id,
                        "SF_Column":     "N/A (Config only)",
                        "Config_Column": cfg_col,
                        "SF_Value":      None,
                        "Config_Value":  cfg_row.get(cfg_col, None),
                        "Match":         "ℹ️ Config Only",
                    })

        self.df_plan_comparison = pd.DataFrame(results)
        self.df_plan_comparison["Config_Cell"] = self.df_plan_comparison.apply(
            lambda r: self._get_config_cell(self.df_config_plan, r["SF_id"], r["Config_Column"]),
            axis=1,
        )
        return self.df_plan_comparison

    def get_plan_mismatches(self) -> pd.DataFrame:
        """Return only the rows where SF and Config plan values differ."""
        if not hasattr(self, "df_plan_comparison"):
            self.validate_plan_sheet()
        return self.df_plan_comparison[self.df_plan_comparison["Match"] == "❌ Mismatch"].reset_index(drop=True)

    # ── Activities sheet validation (top-level parent activities only) ────────

    def validate_activity_sheet(self) -> pd.DataFrame:
        """Compare top-level activities between SF (+ custom content) and Config.

        Strategy:
          - SF side  : parent rows only (``parent_activity_id`` is NaN),
                       merged with Custom Activities on ``external_activity_id``.
          - Config side: deduplicated by ``SF_id`` (first occurrence = parent row).
          - Join key : ``SF_id``.

        Returns:
            DataFrame with columns:
                SF_id, external_activity_id, SF_Column, Config_Column,
                SF_Value, Config_Value, Match
        """
        results = []

        for sf_col, cfg_col in self.ACTIVITY_COLUMN_MAPPING.items():
            for _, sf_row in self.df_sf_act.iterrows():
                sf_id      = sf_row["SF_id"]
                act_id     = sf_row.get("external_activity_id", "")
                cfg_row    = self.df_config_act[self.df_config_act["SF_id"] == sf_id]

                sf_val  = sf_row.get(sf_col, None)
                cfg_val = cfg_row[cfg_col].values[0] if (not cfg_row.empty and cfg_col in cfg_row.columns) else None

                sf_norm  = self._normalise(sf_val)
                cfg_norm = self._normalise(cfg_val)
                match    = sf_norm == cfg_norm

                results.append({
                    "SF_id":               sf_id,
                    "Activity_ID":         act_id,
                    "SF_Column":           sf_col,
                    "Config_Column":       cfg_col,
                    "SF_Value":            sf_val,
                    "Config_Value":        cfg_val,
                    "Match":               "✅ Match" if match else "❌ Mismatch",
                })

        # Config-only fields
        for cfg_col in self.ACTIVITY_CONFIG_ONLY_FIELDS:
            for _, cfg_row in self.df_config_act.iterrows():
                results.append({
                    "SF_id":         cfg_row["SF_id"],
                    "Activity_ID":   cfg_row.get("external_activity_id", ""),
                    "SF_Column":     "N/A (Config only)",
                    "Config_Column": cfg_col,
                    "SF_Value":      None,
                    "Config_Value":  cfg_row.get(cfg_col, None),
                    "Match":         "ℹ️ Config Only",
                })

        self.df_act_comparison = pd.DataFrame(results)
        self.df_act_comparison["Config_Cell"] = self.df_act_comparison.apply(
            lambda r: self._get_config_cell(self.df_config_act, r["SF_id"], r["Config_Column"]),
            axis=1,
        )
        return self.df_act_comparison

    def get_activity_mismatches(self) -> pd.DataFrame:
        """Return only the rows where SF and Config activity values differ."""
        if not hasattr(self, "df_act_comparison"):
            self.validate_activity_sheet()
        return self.df_act_comparison[self.df_act_comparison["Match"] == "❌ Mismatch"].reset_index(drop=True)

    def print_summary(self):
        """Print a full comparison table and a match/mismatch summary."""
        if not hasattr(self, "df_comparison"):
            self.validate_client_sheet()
        print(self.df_comparison.to_string(index=False))
        print("\n── Summary ──────────────────────────────────────────────────────────────")
        print(self.df_comparison["Match"].value_counts().to_string())

    def save_results(self, output_path: str = None):
        """Save the comparison DataFrame to an Excel file.

        Args:
            output_path: Full path for the output file.  Defaults to
                         ``Extract/comparison_result.xlsx``.
        """
        if not hasattr(self, "df_comparison"):
            self.validate_client_sheet()
        if output_path is None:
            output_path = os.path.join(self.extract_folder, "comparison_result.xlsx")
        self.df_comparison.to_excel(output_path, index=False)
        print(f"Comparison saved to: {output_path}")
        return output_path

    # ── helpers ───────────────────────────────────────────────────────────────

    @staticmethod
    def _get_config_cell(df: pd.DataFrame, sf_id: str, cfg_col: str) -> str:
        """Return the Excel cell reference (e.g. 'C5') for sf_id/cfg_col in df."""
        if not cfg_col or cfg_col.startswith("N/A"):
            return "N/A"
        if cfg_col not in df.columns:
            return "N/A"
        matched = df[df["SF_id"] == sf_id]
        if matched.empty:
            return "Not in Config"
        row_excel = int(matched.index[0]) + 2   # +1 header row, +1 for 1-based
        col_idx   = df.columns.get_loc(cfg_col)
        n, col_letter = col_idx + 1, ""
        while n:
            n, r = divmod(n - 1, 26)
            col_letter = chr(65 + r) + col_letter
        return f"{col_letter}{row_excel}"

    @staticmethod
    def _build_act_table_rows(df: pd.DataFrame) -> str:
        """Return HTML <tr> rows for the Activities comparison DataFrame (extra Activity_ID column)."""
        rows = ""
        for _, row in df.iterrows():
            if row["Match"] == "✅ Match":
                css = "match"
            elif row["Match"] == "❌ Mismatch":
                css = "mismatch"
            else:
                css = "config-only"

            def safe(v):
                if v is None or (isinstance(v, float) and pd.isna(v)):
                    return "<span class='null'>—</span>"
                text = str(v).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                return f"<span>{text}</span>"

            cell_val = row.get('Config_Cell', '')
            cell_cls = "cell-ref missing" if cell_val == "Not in Config" else "cell-ref"
            rows += (
                f'<tr class="{css}" data-status="{css}">'
                f"<td>{safe(row['SF_id'])}</td>"
                f"<td>{safe(row['Activity_ID'])}</td>"
                f"<td>{safe(row['SF_Column'])}</td>"
                f"<td>{safe(row['Config_Column'])}</td>"
                f"<td>{safe(row['SF_Value'])}</td>"
                f"<td>{safe(row['Config_Value'])}</td>"
                f"<td class='{cell_cls}'>{cell_val}</td>"
                f"<td class='badge'>{row['Match']}</td>"
                f"</tr>\n"
            )
        return rows

    @staticmethod
    def _build_table_rows(df: pd.DataFrame) -> str:
        """Return HTML <tr> rows for a comparison DataFrame."""
        rows = ""
        for _, row in df.iterrows():
            if row["Match"] == "✅ Match":
                css = "match"
            elif row["Match"] == "❌ Mismatch":
                css = "mismatch"
            else:
                css = "config-only"

            def safe(v):
                if v is None or (isinstance(v, float) and pd.isna(v)):
                    return "<span class='null'>—</span>"
                text = str(v).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                return f"<span>{text}</span>"

            cell_val = row.get('Config_Cell', '')
            cell_cls = "cell-ref missing" if cell_val == "Not in Config" else "cell-ref"
            rows += (
                f'<tr class="{css}" data-status="{css}">'
                f"<td>{safe(row['SF_id'])}</td>"
                f"<td>{safe(row['SF_Column'])}</td>"
                f"<td>{safe(row['Config_Column'])}</td>"
                f"<td>{safe(row['SF_Value'])}</td>"
                f"<td>{safe(row['Config_Value'])}</td>"
                f"<td class='{cell_cls}'>{cell_val}</td>"
                f"<td class='badge'>{row['Match']}</td>"
                f"</tr>\n"
            )
        return rows

    @staticmethod
    def _summary_cards(df: pd.DataFrame) -> str:
        """Return HTML summary card grid for a comparison DataFrame."""
        total       = len(df)
        matches     = (df["Match"] == "✅ Match").sum()
        mismatches  = (df["Match"] == "❌ Mismatch").sum()
        config_only = (df["Match"] == "ℹ️ Config Only").sum()
        return f"""
    <div class="summary-grid">
      <div class="card total"><div class="num">{total}</div><div class="label">Total Fields</div></div>
      <div class="card matches"><div class="num">{matches}</div><div class="label">Matches</div></div>
      <div class="card mismatches"><div class="num">{mismatches}</div><div class="label">Mismatches</div></div>
      <div class="card config-only"><div class="num">{config_only}</div><div class="label">Config Only</div></div>
    </div>"""

    def generate_html_report(self, output_path: str = None) -> str:
        """Generate a styled HTML report with a left sidebar navigation.

        Each nav item in the sidebar corresponds to a test section.
        Currently contains one section: Config Comparison (4 sheet tabs).
        New sections can be appended as additional nav items + content panels.

        Args:
            output_path: Full path for the HTML file.  Defaults to
                         ``reports/comparison_<timestamp>.html`` relative to
                         the project root.

        Returns:
            The path the report was written to.
        """
        if not hasattr(self, "df_comparison"):
            self.validate_client_sheet()
        if not hasattr(self, "df_aff_comparison"):
            self.validate_affiliation_sheet()
        if not hasattr(self, "df_plan_comparison"):
            self.validate_plan_sheet()
        if not hasattr(self, "df_act_comparison"):
            self.validate_activity_sheet()

        run_time     = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        client_cards = self._summary_cards(self.df_comparison)
        aff_cards    = self._summary_cards(self.df_aff_comparison)
        plan_cards   = self._summary_cards(self.df_plan_comparison)
        act_cards    = self._summary_cards(self.df_act_comparison)
        client_rows  = self._build_table_rows(self.df_comparison)
        aff_rows     = self._build_table_rows(self.df_aff_comparison)
        plan_rows    = self._build_table_rows(self.df_plan_comparison)
        act_rows     = self._build_act_table_rows(self.df_act_comparison)

        # ── overall totals ───────────────────────────────────────────────────
        df_all        = pd.concat([self.df_comparison, self.df_aff_comparison,
                                   self.df_plan_comparison, self.df_act_comparison],
                                  ignore_index=True)
        overall_total = len(df_all)
        overall_match = (df_all["Match"] == "✅ Match").sum()
        overall_mis   = (df_all["Match"] == "❌ Mismatch").sum()
        overall_cfg   = (df_all["Match"] == "ℹ️ Config Only").sum()

        std_thead = """<thead><tr>
          <th>SF ID</th><th>SF Column</th><th>Config Column</th>
          <th>SF Value</th><th>Config Value</th><th>Config Cell</th><th>Status</th>
        </tr></thead>"""

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>Config Comparison Report</title>
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

    /* ── Layout ─────────────────────────────────────────────────────────── */
    html, body {{ height: 100%; }}
    body {{
      font-family: Arial, sans-serif;
      background: #f0f2f5;
      color: #333;
      display: flex;
      height: 100vh;
      overflow: hidden;
    }}

    /* ── Sidebar ─────────────────────────────────────────────────────────── */
    .sidebar {{
      width: 240px;
      min-width: 240px;
      background: #1a3c5e;
      display: flex;
      flex-direction: column;
      height: 100vh;
      overflow: hidden;
      transition: width .25s ease, min-width .25s ease;
      position: relative;
      flex-shrink: 0;
    }}
    .sidebar.collapsed {{
      width: 0;
      min-width: 0;
    }}
    .sidebar.collapsed .sidebar-inner {{
      opacity: 0;
      pointer-events: none;
    }}
    .sidebar-inner {{
      width: 240px;        /* fixed so content doesn't reflow during animate */
      display: flex;
      flex-direction: column;
      height: 100vh;
      overflow-y: auto;
      transition: opacity .15s ease;
    }}
    /* ── Toggle button ──────────────────────────────────────────────────── */
    .sidebar-toggle {{
      position: fixed;
      top: 14px;
      left: 200px;
      z-index: 999;
      width: 28px;
      height: 28px;
      border-radius: 50%;
      background: #1a3c5e;
      border: 2px solid rgba(255,255,255,.25);
      color: #fff;
      font-size: 13px;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      transition: left .25s ease, background .15s, transform .25s ease;
      box-shadow: 0 2px 6px rgba(0,0,0,.25);
      user-select: none;
    }}
    .sidebar-toggle:hover {{ background: #2a5a8e; }}
    .sidebar-toggle.collapsed {{
      left: 8px;
    }}
    .sidebar-brand {{
      padding: 22px 20px 18px;
      border-bottom: 1px solid rgba(255,255,255,.12);
    }}
    .sidebar-brand .brand-title {{
      font-size: 1em;
      font-weight: 700;
      color: #fff;
      letter-spacing: .4px;
      line-height: 1.3;
    }}
    .sidebar-brand .brand-sub {{
      font-size: .72em;
      color: rgba(255,255,255,.55);
      margin-top: 3px;
    }}
    .sidebar-section-label {{
      font-size: .68em;
      font-weight: 700;
      color: rgba(255,255,255,.4);
      letter-spacing: 1px;
      text-transform: uppercase;
      padding: 18px 20px 6px;
    }}
    .nav-item {{
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 10px 20px;
      cursor: pointer;
      font-size: .88em;
      color: rgba(255,255,255,.75);
      border-left: 3px solid transparent;
      transition: background .15s, color .15s, border-color .15s;
      user-select: none;
    }}
    .nav-item:hover {{ background: rgba(255,255,255,.07); color: #fff; }}
    .nav-item.active {{
      background: rgba(255,255,255,.11);
      color: #fff;
      border-left-color: #4da6ff;
      font-weight: 600;
    }}
    .nav-item .nav-icon {{ font-size: 1em; opacity: .85; }}
    .nav-badge {{
      margin-left: auto;
      background: #dc3545;
      color: #fff;
      font-size: .68em;
      font-weight: 700;
      padding: 2px 7px;
      border-radius: 10px;
      display: none;
    }}
    .nav-badge.show {{ display: inline-block; }}

    /* ── Main content ────────────────────────────────────────────────────── */
    .main {{
      flex: 1;
      overflow-y: auto;
      padding: 28px 32px;
    }}

    /* ── Sections (one per nav item) ─────────────────────────────────────── */
    .section {{ display: none; }}
    .section.active {{ display: block; }}

    .section-header {{ margin-bottom: 20px; }}
    .section-header h1 {{
      font-size: 1.35em;
      font-weight: 700;
      color: #1a3c5e;
    }}
    .section-header .meta {{
      font-size: .8em;
      color: #888;
      margin-top: 5px;
      line-height: 1.6;
    }}
    .section-header .meta strong {{ color: #555; }}

    /* ── Overall summary cards ───────────────────────────────────────────── */
    .overall-grid {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 14px;
      margin-bottom: 28px;
    }}
    .card {{
      background: #fff;
      border-radius: 10px;
      padding: 18px 20px;
      box-shadow: 0 1px 5px rgba(0,0,0,.08);
      text-align: center;
    }}
    .card .num   {{ font-size: 2em; font-weight: 700; line-height: 1.1; }}
    .card .label {{ font-size: .78em; color: #888; margin-top: 5px; }}
    .card.total       .num {{ color: #1a3c5e; }}
    .card.matches     .num {{ color: #28a745; }}
    .card.mismatches  .num {{ color: #dc3545; }}
    .card.config-only .num {{ color: #007bff; }}

    /* ── Tabs ────────────────────────────────────────────────────────────── */
    .tabs {{
      display: flex;
      gap: 4px;
      margin-bottom: -1px;
    }}
    .tab-btn {{
      padding: 9px 22px;
      border: 1px solid #dee2e6;
      border-bottom: none;
      border-radius: 6px 6px 0 0;
      background: #e9ecef;
      cursor: pointer;
      font-size: .85em;
      font-weight: 600;
      color: #555;
      transition: background .12s, color .12s;
    }}
    .tab-btn.active {{
      background: #fff;
      color: #1a3c5e;
      border-bottom: 1px solid #fff;
    }}
    .tab-panel {{
      display: none;
      border: 1px solid #dee2e6;
      border-radius: 0 6px 6px 6px;
      padding: 22px;
      background: #fff;
    }}
    .tab-panel.active {{ display: block; }}
    .tab-panel h2 {{
      font-size: 1em;
      color: #1a3c5e;
      margin-bottom: 14px;
    }}

    /* ── Per-sheet summary ───────────────────────────────────────────────── */
    .summary-grid {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 10px;
      margin-bottom: 18px;
    }}
    .summary-grid .card .num {{ font-size: 1.5em; }}

    /* ── Filter bar ──────────────────────────────────────────────────────── */
    .filter-bar {{
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 14px;
      flex-wrap: wrap;
    }}
    .filter-bar span {{ font-size: .8em; color: #888; font-weight: 600; }}
    .filter-btn {{
      padding: 4px 14px;
      border: 1px solid #dee2e6;
      border-radius: 20px;
      background: #f8f9fa;
      cursor: pointer;
      font-size: .78em;
      font-weight: 600;
      color: #555;
      transition: all .15s;
    }}
    .filter-btn.active {{ background: #1a3c5e; color: #fff; border-color: #1a3c5e; }}
    .filter-btn:hover:not(.active) {{ background: #e9ecef; }}

    /* ── Table ───────────────────────────────────────────────────────────── */
    .table-wrap {{ overflow-x: auto; }}
    table  {{ border-collapse: collapse; width: 100%; }}
    thead  {{ background: #1a3c5e; color: #fff; }}
    th, td {{
      padding: 9px 12px;
      text-align: left;
      font-size: .82em;
      border-bottom: 1px solid #e9ecef;
      vertical-align: top;
    }}
    tr.match       {{ background: #f0fff4; }}
    tr.mismatch    {{ background: #fff5f5; }}
    tr.config-only {{ background: #f0f8ff; }}
    tr:hover       {{ filter: brightness(97%); }}
    td span        {{ word-break: break-word; }}
    td .null       {{ color: #bbb; font-style: italic; }}
    .badge         {{ font-weight: 600; white-space: nowrap; }}
    tr.match .badge       {{ color: #28a745; }}
    tr.mismatch .badge    {{ color: #dc3545; }}
    tr.config-only .badge {{ color: #007bff; }}
    .cell-ref {{ font-family: monospace; font-size: .82em; color: #6f42c1; font-weight: 600; white-space: nowrap; }}
    .cell-ref.missing {{ color: #dc3545; font-family: inherit; font-style: italic; font-weight: 400; }}
  </style>
</head>
<body>

  <!-- ── Sidebar toggle button (outside sidebar so it stays visible) ────── -->
  <button class="sidebar-toggle" id="sidebarToggle" onclick="toggleSidebar()" title="Toggle sidebar">&#x276E;</button>

  <!-- ── Sidebar ──────────────────────────────────────────────────────────── -->
  <aside class="sidebar" id="sidebar">
    <div class="sidebar-inner">
      <div class="sidebar-brand">
        <div class="brand-title">Optum Automation</div>
        <div class="brand-sub">E2E Test Reports</div>
      </div>

      <div class="sidebar-section-label">Reports</div>

      <!-- Add more nav-items here as new test sections are added -->
      <div class="nav-item active" onclick="showSection('config-comparison', this)">
        <span class="nav-icon">📊</span>
        Config Comparison
        <span class="nav-badge{' show' if overall_mis > 0 else ''}" id="badge-config-comparison">{overall_mis if overall_mis > 0 else ''}</span>
      </div>
    </div>
  </aside>

  <!-- ── Main content ──────────────────────────────────────────────────────── -->
  <main class="main">

    <!-- ══ Config Comparison section ══════════════════════════════════════════ -->
    <div id="section-config-comparison" class="section active">

      <div class="section-header">
        <h1>Config Comparison</h1>
        <div class="meta">
          Generated: <strong>{run_time}</strong> &nbsp;·&nbsp;
          SF File: <strong>{os.path.basename(self.sf_file)}</strong> &nbsp;·&nbsp;
          Config File: <strong>{os.path.basename(self.cfg_file)}</strong>
        </div>
      </div>

      <!-- Overall summary -->
      <div class="overall-grid">
        <div class="card total">
          <div class="num">{overall_total}</div>
          <div class="label">Total Fields</div>
        </div>
        <div class="card matches">
          <div class="num">{overall_match}</div>
          <div class="label">Matches</div>
        </div>
        <div class="card mismatches">
          <div class="num">{overall_mis}</div>
          <div class="label">Mismatches</div>
        </div>
        <div class="card config-only">
          <div class="num">{overall_cfg}</div>
          <div class="label">Config Only</div>
        </div>
      </div>

      <!-- Sheet tabs -->
      <div class="tabs">
        <button class="tab-btn active" onclick="showTab('cc','client',this)">Client</button>
        <button class="tab-btn"        onclick="showTab('cc','affiliation',this)">Affiliation</button>
        <button class="tab-btn"        onclick="showTab('cc','plan',this)">Plan</button>
        <button class="tab-btn"        onclick="showTab('cc','activities',this)">Activities</button>
      </div>

      <!-- Client tab -->
      <div id="cc-tab-client" class="tab-panel active">
        <h2>Client Sheet</h2>
        {client_cards}
        <div class="filter-bar">
          <span>Show:</span>
          <button class="filter-btn active" onclick="filterRows('cc-tab-client','all',this)">All</button>
          <button class="filter-btn" onclick="filterRows('cc-tab-client','mismatch',this)">❌ Mismatches</button>
          <button class="filter-btn" onclick="filterRows('cc-tab-client','match',this)">✅ Matches</button>
          <button class="filter-btn" onclick="filterRows('cc-tab-client','config-only',this)">ℹ️ Config Only</button>
        </div>
        <div class="table-wrap">
          <table>{std_thead}<tbody>{client_rows}</tbody></table>
        </div>
      </div>

      <!-- Affiliation tab -->
      <div id="cc-tab-affiliation" class="tab-panel">
        <h2>Affiliation Sheet</h2>
        {aff_cards}
        <div class="filter-bar">
          <span>Show:</span>
          <button class="filter-btn active" onclick="filterRows('cc-tab-affiliation','all',this)">All</button>
          <button class="filter-btn" onclick="filterRows('cc-tab-affiliation','mismatch',this)">❌ Mismatches</button>
          <button class="filter-btn" onclick="filterRows('cc-tab-affiliation','match',this)">✅ Matches</button>
          <button class="filter-btn" onclick="filterRows('cc-tab-affiliation','config-only',this)">ℹ️ Config Only</button>
        </div>
        <div class="table-wrap">
          <table>{std_thead}<tbody>{aff_rows}</tbody></table>
        </div>
      </div>

      <!-- Plan tab -->
      <div id="cc-tab-plan" class="tab-panel">
        <h2>Plan Sheet</h2>
        {plan_cards}
        <div class="filter-bar">
          <span>Show:</span>
          <button class="filter-btn active" onclick="filterRows('cc-tab-plan','all',this)">All</button>
          <button class="filter-btn" onclick="filterRows('cc-tab-plan','mismatch',this)">❌ Mismatches</button>
          <button class="filter-btn" onclick="filterRows('cc-tab-plan','match',this)">✅ Matches</button>
          <button class="filter-btn" onclick="filterRows('cc-tab-plan','config-only',this)">ℹ️ Config Only</button>
        </div>
        <div class="table-wrap">
          <table>{std_thead}<tbody>{plan_rows}</tbody></table>
        </div>
      </div>

      <!-- Activities tab -->
      <div id="cc-tab-activities" class="tab-panel">
        <h2>Activities Sheet (top-level parent activities)</h2>
        {act_cards}
        <div class="filter-bar">
          <span>Show:</span>
          <button class="filter-btn active" onclick="filterRows('cc-tab-activities','all',this)">All</button>
          <button class="filter-btn" onclick="filterRows('cc-tab-activities','mismatch',this)">❌ Mismatches</button>
          <button class="filter-btn" onclick="filterRows('cc-tab-activities','match',this)">✅ Matches</button>
          <button class="filter-btn" onclick="filterRows('cc-tab-activities','config-only',this)">ℹ️ Config Only</button>
        </div>
        <div class="table-wrap">
          <table>
            <thead><tr>
              <th>SF ID</th><th>Activity ID</th><th>SF Column</th><th>Config Column</th>
              <th>SF Value</th><th>Config Value</th><th>Config Cell</th><th>Status</th>
            </tr></thead>
            <tbody>{act_rows}</tbody>
          </table>
        </div>
      </div>

    </div><!-- /section-config-comparison -->

    <!-- ══ Future sections go here ════════════════════════════════════════════
         Example:
         <div id="section-my-new-test" class="section">
           ...
         </div>
    ══════════════════════════════════════════════════════════════════════════ -->

  </main>

  <script>
    function toggleSidebar() {{
      const sb  = document.getElementById('sidebar');
      const btn = document.getElementById('sidebarToggle');
      const collapsed = sb.classList.toggle('collapsed');
      btn.classList.toggle('collapsed', collapsed);
      // Flip the arrow icon
      btn.innerHTML = collapsed ? '&#x276F;' : '&#x276E;';
    }}

    function showSection(name, navEl) {{
      document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
      document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
      document.getElementById('section-' + name).classList.add('active');
      navEl.classList.add('active');
    }}

    function showTab(prefix, name, btn) {{
      const panelId = prefix + '-tab-';
      document.querySelectorAll('[id^="' + panelId + '"]').forEach(p => p.classList.remove('active'));
      btn.closest('.section, .tab-panel')
         ?.closest('.section')
         ?.querySelectorAll('.tab-btn')
         .forEach(b => b.classList.remove('active'));
      // simpler: remove active from all sibling tab-btns in the same tabs div
      btn.closest('.tabs').querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      document.getElementById(panelId + name).classList.add('active');
      btn.classList.add('active');
    }}

    function filterRows(panelId, status, btnEl) {{
      document.querySelectorAll('#' + panelId + ' tbody tr').forEach(tr => {{
        tr.style.display = (status === 'all' || tr.dataset.status === status) ? '' : 'none';
      }});
      btnEl.closest('.filter-bar').querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      btnEl.classList.add('active');
    }}
  </script>
</body>
</html>"""

        if output_path is None:
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            reports_dir  = os.path.join(project_root, "reports")
            os.makedirs(reports_dir, exist_ok=True)
            timestamp   = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = os.path.join(reports_dir, f"comparison_{timestamp}.html")

        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html)

        print(f"HTML report saved to: {output_path}")
        return output_path


# ── Allow running directly ────────────────────────────────────────────────────
if __name__ == "__main__":
    sf_fname = input("Enter SF extract filename: ").strip()
    if not sf_fname:
        raise ValueError("SF extract filename is required.")
    cc = ConfigComparison(sf_filename=sf_fname)

    print("\n═══════════════ CLIENT SHEET ═══════════════")
    cc.validate_client_sheet()
    cc.print_summary()

    print("\n═══════════════ AFFILIATION SHEET ══════════")
    df_aff = cc.validate_affiliation_sheet()
    print(df_aff.to_string(index=False))
    print("\n── Summary ──────────────────────────────────────────────────────────────")
    print(df_aff["Match"].value_counts().to_string())

    print("\n═══════════════ PLAN SHEET ═════════════════")
    df_plan = cc.validate_plan_sheet()
    print(df_plan.to_string(index=False))
    print("\n── Summary ──────────────────────────────────────────────────────────────")
    print(df_plan["Match"].value_counts().to_string())

    print("\n═══════════════ ACTIVITIES SHEET ═══════════════")
    df_act = cc.validate_activity_sheet()
    print(df_act.to_string(index=False))
    print("\n── Summary ──────────────────────────────────────────────────────────────")
    print(df_act["Match"].value_counts().to_string())

    cc.generate_html_report()
