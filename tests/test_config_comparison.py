import sys
import os
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from services.Config_Comparison import ConfigComparison
import conftest

REPORTS_DIR = os.path.join(os.path.dirname(__file__), "..", "reports")


@pytest.fixture(scope="module")
def comparison():
    """Return the shared ConfigComparison instance created at session start."""
    return conftest.CC_INSTANCE


class TestClientSheetValidation:
    """Test suite for the 'client' sheet comparison between SF and Config extracts."""

    def test_data_loaded_successfully(self, comparison):
        """Both extract DataFrames must load with at least one row."""
        assert not comparison.df_sf.empty, "Salesforce extract is empty"
        assert not comparison.df_config.empty, "Config extract is empty"

    def test_validate_client_sheet_returns_dataframe(self, comparison):
        """validate_client_sheet() must return a non-empty DataFrame."""
        df = comparison.validate_client_sheet()
        assert df is not None, "validate_client_sheet() returned None"
        assert len(df) > 0, "Comparison DataFrame has no rows"

    def test_comparison_has_required_columns(self, comparison):
        """Result DataFrame must contain all expected columns."""
        df = comparison.validate_client_sheet()
        expected_columns = {"SF_id", "SF_Column", "Config_Column", "SF_Value", "Config_Value", "Match"}
        assert expected_columns.issubset(set(df.columns)), (
            f"Missing columns: {expected_columns - set(df.columns)}"
        )

    def test_all_sf_ids_matched_in_config(self, comparison):
        """Every SF_id in the SF extract must have a corresponding row in the Config extract."""
        unmatched = []
        for sf_id in comparison.df_sf["SF_id"].unique():
            if sf_id not in comparison.df_config["SF_id"].values:
                unmatched.append(sf_id)
        assert not unmatched, f"SF_ids not found in Config extract: {unmatched}"

    def test_comparison_results(self, comparison):
        import warnings

        df = comparison.validate_client_sheet()
        mismatches = df[df["Match"] == "❌ Mismatch"]

        if mismatches.empty:
            print("\n✅ All fields match between SF and Config extracts.")
        else:
            for _, row in mismatches.iterrows():
                warnings.warn(
                    f"MISMATCH | SF_id: {row['SF_id']} | Field: {row['SF_Column']} "
                    f"| SF: {row['SF_Value']!r} → Config: {row['Config_Value']!r}",
                    UserWarning,
                    stacklevel=2,
                )
            print(
                f"\n⚠️  {len(mismatches)} field(s) need to be updated in the Config extract:\n"
                + mismatches[["SF_Column", "SF_Value", "Config_Value"]].to_string(index=False)
            )

    def test_key_fields_match(self, comparison):
        """Critical identity fields (SF_id, client_id, name) must always match."""
        key_fields = ["SF_id", "client_id", "name", "legal_name", "slug"]
        df = comparison.validate_client_sheet()

        for field in key_fields:
            field_rows = df[df["SF_Column"] == field]
            mismatches = field_rows[field_rows["Match"] == "❌ Mismatch"]
            assert mismatches.empty, (
                f"Key field '{field}' has mismatches:\n"
                f"{mismatches[['SF_Value', 'Config_Value']].to_string(index=False)}"
            )

    def test_save_results(self, comparison, tmp_path):
        df = comparison.validate_client_sheet()
        output_file = str(tmp_path / "comparison_result.xlsx")
        comparison.save_results(output_path=output_file)
        assert os.path.exists(output_file), "Output Excel file was not created"

    def test_get_mismatches_returns_only_mismatches(self, comparison):
        comparison.validate_client_sheet()
        mismatches = comparison.get_mismatches()
        assert all(mismatches["Match"] == "❌ Mismatch"), (
            "get_mismatches() returned rows that are not mismatches"
        )

    def test_generate_html_report(self, comparison, tmp_path):
        comparison.validate_client_sheet()
        report_path = comparison.generate_html_report(
            output_path=str(tmp_path / "comparison_report.html")
        )
        assert os.path.exists(report_path), "HTML report file was not created"
        with open(report_path, encoding="utf-8") as f:
            content = f.read()
        assert "<table"       in content, "Report is missing the comparison table"
        assert "summary-grid" in content, "Report is missing the summary cards"
        assert "❌ Mismatch"  in content, "Report should contain at least one mismatch row"
        assert "✅ Match"     in content, "Report should contain at least one match row"
        assert "Client"          in content, "Report is missing the Client sheet tab"
        assert "Affiliation"     in content, "Report is missing the Affiliation sheet tab"
        assert "tab-affiliation" in content, "Report is missing the Affiliation tab panel"
        assert "Plan"            in content, "Report is missing the Plan sheet tab"
        assert "tab-plan"        in content, "Report is missing the Plan tab panel"


class TestAffiliationSheetValidation:

    def test_affiliation_data_loaded_successfully(self, comparison):
        assert not comparison.df_sf_aff.empty,     "SF affiliation sheet is empty"
        assert not comparison.df_config_aff.empty, "Config affiliation sheet is empty"

    def test_affiliation_row_counts_match(self, comparison):
        assert len(comparison.df_sf_aff) == len(comparison.df_config_aff), (
            f"Row count mismatch: SF has {len(comparison.df_sf_aff)} rows, "
            f"Config has {len(comparison.df_config_aff)} rows"
        )

    def test_validate_affiliation_sheet_returns_dataframe(self, comparison):
        df = comparison.validate_affiliation_sheet()
        assert df is not None, "validate_affiliation_sheet() returned None"
        assert len(df) > 0,    "Affiliation comparison DataFrame has no rows"

    def test_affiliation_comparison_has_required_columns(self, comparison):
        df = comparison.validate_affiliation_sheet()
        expected_columns = {"SF_id", "SF_Column", "Config_Column", "SF_Value", "Config_Value", "Match"}
        assert expected_columns.issubset(set(df.columns)), (
            f"Missing columns: {expected_columns - set(df.columns)}"
        )

    def test_all_affiliation_sf_ids_matched_in_config(self, comparison):
        unmatched = [
            sf_id for sf_id in comparison.df_sf_aff["SF_id"].unique()
            if sf_id not in comparison.df_config_aff["SF_id"].values
        ]
        assert not unmatched, f"Affiliation SF_ids not found in Config: {unmatched}"

    def test_affiliation_comparison_results(self, comparison):
        import warnings

        df = comparison.validate_affiliation_sheet()
        mismatches = df[df["Match"] == "❌ Mismatch"]

        if mismatches.empty:
            print("\n✅ All affiliation fields match between SF and Config extracts.")
        else:
            for _, row in mismatches.iterrows():
                warnings.warn(
                    f"AFFILIATION MISMATCH | SF_id: {row['SF_id']} | Field: {row['SF_Column']} "
                    f"| SF: {row['SF_Value']!r} → Config: {row['Config_Value']!r}",
                    UserWarning,
                    stacklevel=2,
                )
            print(
                f"\n⚠️  {len(mismatches)} affiliation field(s) need to be updated in the Config extract:\n"
                + mismatches[["SF_Column", "SF_Value", "Config_Value"]].to_string(index=False)
            )

    def test_affiliation_key_fields_match(self, comparison):
        key_fields = ["SF_id", "name", "external_affiliation_id", "partner", "employer_name"]
        df = comparison.validate_affiliation_sheet()

        for field in key_fields:
            field_rows = df[df["SF_Column"] == field]
            mismatches = field_rows[field_rows["Match"] == "❌ Mismatch"]
            assert mismatches.empty, (
                f"Key affiliation field '{field}' has mismatches:\n"
                f"{mismatches[['SF_id', 'SF_Value', 'Config_Value']].to_string(index=False)}"
            )

    def test_get_affiliation_mismatches_returns_only_mismatches(self, comparison):
        comparison.validate_affiliation_sheet()
        mismatches = comparison.get_affiliation_mismatches()
        if not mismatches.empty:
            assert all(mismatches["Match"] == "❌ Mismatch"), (
                "get_affiliation_mismatches() returned rows that are not mismatches"
            )


class TestPlanSheetValidation:

    def test_plan_data_loaded_successfully(self, comparison):
        assert not comparison.df_sf_plan.empty,     "SF plan sheet is empty"
        assert not comparison.df_config_plan.empty, "Config plan sheet is empty"

    def test_plan_row_counts_match(self, comparison):
        """Every SF plan row must have a matching Config plan row by SF_id.
        Extra Config-only rows (no SF counterpart) are allowed and reported separately."""
        sf_ids = set(comparison.df_sf_plan["SF_id"].dropna().astype(str))
        config_matched_ids = set(
            comparison.df_config_plan["SF_id"].dropna().astype(str)
        ) & sf_ids
        assert sf_ids == config_matched_ids, (
            f"Some SF plan rows have no Config counterpart: "
            f"{sf_ids - config_matched_ids}"
        )

    def test_validate_plan_sheet_returns_dataframe(self, comparison):
        df = comparison.validate_plan_sheet()
        assert df is not None, "validate_plan_sheet() returned None"
        assert len(df) > 0,    "Plan comparison DataFrame has no rows"

    def test_plan_comparison_has_required_columns(self, comparison):
        df = comparison.validate_plan_sheet()
        expected_columns = {"SF_id", "SF_Column", "Config_Column", "SF_Value", "Config_Value", "Match"}
        assert expected_columns.issubset(set(df.columns)), (
            f"Missing columns: {expected_columns - set(df.columns)}"
        )

    def test_all_plan_sf_ids_matched_in_config(self, comparison):
        unmatched = [
            sf_id for sf_id in comparison.df_sf_plan["SF_id"].unique()
            if sf_id not in comparison.df_config_plan["SF_id"].values
        ]
        assert not unmatched, f"Plan SF_ids not found in Config: {unmatched}"

    def test_plan_comparison_results(self, comparison):

        import warnings

        df = comparison.validate_plan_sheet()
        mismatches = df[df["Match"] == "❌ Mismatch"]

        if mismatches.empty:
            print("\n✅ All plan fields match between SF and Config extracts.")
        else:
            for _, row in mismatches.iterrows():
                warnings.warn(
                    f"PLAN MISMATCH | SF_id: {row['SF_id']} | Field: {row['SF_Column']} "
                    f"| SF: {row['SF_Value']!r} → Config: {row['Config_Value']!r}",
                    UserWarning,
                    stacklevel=2,
                )
            print(
                f"\n⚠️  {len(mismatches)} plan field(s) need to be updated in the Config extract:\n"
                + mismatches[["SF_Column", "SF_Value", "Config_Value"]].to_string(index=False)
            )

    def test_plan_key_fields_match(self, comparison):
        key_fields = ["SF_id", "plan_name", "affiliations", "reward_max_cap"]
        df = comparison.validate_plan_sheet()

        for field in key_fields:
            field_rows = df[df["SF_Column"] == field]
            mismatches = field_rows[field_rows["Match"] == "❌ Mismatch"]
            assert mismatches.empty, (
                f"Key plan field '{field}' has mismatches:\n"
                f"{mismatches[['SF_id', 'SF_Value', 'Config_Value']].to_string(index=False)}"
            )

    def test_get_plan_mismatches_returns_only_mismatches(self, comparison):
        comparison.validate_plan_sheet()
        mismatches = comparison.get_plan_mismatches()
        if not mismatches.empty:
            assert all(mismatches["Match"] == "❌ Mismatch"), (
                "get_plan_mismatches() returned rows that are not mismatches"
            )
