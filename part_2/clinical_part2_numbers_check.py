#!/usr/bin/env python3
"""
Standalone verification script for the Clinical Application Part 2 write-up.

It loads the CAST clinical dataset, computes resting heart rate as the 5th
percentile of each subject's 24-hour heart-rate time series, joins age/sex
metadata, and prints the summary numbers needed to support the clinical
conclusion.

Run from the project root, for example:
    python3 clinical_part2_numbers_check.py

Or provide the dataset directory explicitly:
    python3 clinical_part2_numbers_check.py --data-dir ./datasets/crisdb
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


DEFAULT_DATA_DIR = Path("./datasets/crisdb")
DEFAULT_MIN_GROUP_SIZE = 30


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Print summary numbers for the Clinical Application Part 2 write-up."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=DEFAULT_DATA_DIR,
        help="Directory containing metadata.csv and subject .npz files. Default: ./datasets/crisdb",
    )
    parser.add_argument(
        "--min-group-size",
        type=int,
        default=DEFAULT_MIN_GROUP_SIZE,
        help="Threshold used to flag small age/sex groups. Default: 30",
    )
    return parser.parse_args()


def load_metadata(data_dir: Path) -> pd.DataFrame:
    """Load metadata.csv and validate required columns."""
    metadata_path = data_dir / "metadata.csv"
    if not metadata_path.exists():
        raise FileNotFoundError(f"Could not find metadata file: {metadata_path}")

    metadata = pd.read_csv(metadata_path)
    required_columns = {"subject", "age", "sex"}
    missing = required_columns - set(metadata.columns)
    if missing:
        raise ValueError(
            f"metadata.csv is missing required columns: {sorted(missing)}. "
            f"Found columns: {metadata.columns.tolist()}"
        )

    metadata = metadata.copy()
    metadata["subject"] = metadata["subject"].astype(str)
    return metadata


def subject_from_npz(filename: Path) -> str:
    """Extract subject ID from an .npz filename."""
    return filename.stem


def compute_resting_heart_rate(filename: Path) -> float:
    """Compute resting heart rate as the 5th percentile of the HR time series."""
    with np.load(filename) as payload:
        if "hr" not in payload:
            raise KeyError(f"File {filename} does not contain an 'hr' array.")
        hr = payload["hr"]

    return float(np.percentile(hr, 5))


def build_clinical_dataframe(data_dir: Path, metadata: pd.DataFrame) -> pd.DataFrame:
    """Build dataframe with subject, age_group, sex, and resting heart rate."""
    npz_files = sorted(data_dir.glob("*.npz"))
    if not npz_files:
        raise FileNotFoundError(f"No .npz files found in {data_dir}")

    metadata_lookup = metadata.set_index("subject")
    rows: list[dict[str, object]] = []
    missing_subjects: list[str] = []

    for filename in npz_files:
        subject = subject_from_npz(filename)
        if subject not in metadata_lookup.index:
            missing_subjects.append(subject)
            continue

        rows.append(
            {
                "subject": subject,
                "age_group": metadata_lookup.loc[subject, "age"],
                "sex": metadata_lookup.loc[subject, "sex"],
                "rhr": compute_resting_heart_rate(filename),
            }
        )

    if missing_subjects:
        print(
            "WARNING: These .npz subjects were skipped because they were not found "
            f"in metadata.csv: {missing_subjects[:10]}"
            + (" ..." if len(missing_subjects) > 10 else "")
        )

    if not rows:
        raise ValueError("No usable subject rows were created.")

    df = pd.DataFrame(rows)
    df["age_group"] = df["age_group"].astype(str)
    df["sex"] = df["sex"].astype(str)
    return df


def print_section(title: str) -> None:
    """Print a readable section header."""
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


def find_column(columns: pd.Index, candidates: tuple[str, ...]) -> str | None:
    """Find a column by case-insensitive candidate labels."""
    normalized = {str(col).strip().lower(): col for col in columns}
    for candidate in candidates:
        key = candidate.strip().lower()
        if key in normalized:
            return normalized[key]
    return None


def print_age_range_summary(
    age_sex_summary: pd.DataFrame,
    start_age: int,
    end_age: int,
    title: str,
) -> None:
    """Print age-sex summary rows whose age-group lower bound is in a range."""
    def lower_bound(age_group: str) -> int | None:
        first = str(age_group).split("-")[0].strip()
        try:
            return int(first)
        except ValueError:
            return None

    temp = age_sex_summary.copy()
    temp["_age_lower"] = temp["age_group"].map(lower_bound)
    selected = temp[
        temp["_age_lower"].notna()
        & (temp["_age_lower"] >= start_age)
        & (temp["_age_lower"] <= end_age)
    ].drop(columns="_age_lower")

    print_section(title)
    if selected.empty:
        print(f"No age groups found between {start_age} and {end_age}.")
    else:
        print(selected.to_string(index=False))


def print_writeup_checks(df: pd.DataFrame, min_group_size: int) -> None:
    """Print all numerical checks supporting the clinical write-up."""
    print_section("0. Dataset overview")
    print(f"Total subjects used: {len(df)}")
    print(f"Columns: {df.columns.tolist()}")
    print(f"Age groups: {sorted(df['age_group'].unique().tolist())}")
    print(f"Sex labels: {sorted(df['sex'].unique().tolist())}")

    print_section("1. Sample count by sex")
    print(df["sex"].value_counts(dropna=False).to_string())

    print_section("2. Sample count by age group and sex")
    count_table = pd.crosstab(df["age_group"], df["sex"], margins=True, margins_name="Total")
    print(count_table.to_string())

    print_section(f"3. Age-sex groups with fewer than {min_group_size} samples")
    small_groups = (
        df.groupby(["age_group", "sex"])
        .size()
        .reset_index(name="n")
        .query("n < @min_group_size")
        .sort_values(["age_group", "sex"])
    )
    if small_groups.empty:
        print(f"No age-sex groups have fewer than {min_group_size} samples.")
    else:
        print(small_groups.to_string(index=False))

    print_section("4. Resting heart rate summary by sex")
    sex_summary = (
        df.groupby("sex")["rhr"]
        .agg(count="count", mean="mean", median="median", std="std", min="min", max="max")
        .round(2)
    )
    print(sex_summary.to_string())

    print_section("5. Resting heart rate summary by age group and sex")
    age_sex_summary = (
        df.groupby(["age_group", "sex"])["rhr"]
        .agg(count="count", mean="mean", median="median", std="std", min="min", max="max")
        .round(2)
        .reset_index()
        .sort_values(["age_group", "sex"])
    )
    print(age_sex_summary.to_string(index=False))

    print_section("6. Variation comparison: average within-age-group RHR std by sex")
    variation_by_sex = age_sex_summary.groupby("sex")["std"].mean().round(2)
    print(variation_by_sex.to_string())

    print_section("7. Mean RHR comparison between women and men by age group")
    pivot_mean = df.groupby(["age_group", "sex"])["rhr"].mean().unstack().round(2)
    print(pivot_mean.to_string())

    female_col = find_column(pivot_mean.columns, ("female", "f", "women", "woman"))
    male_col = find_column(pivot_mean.columns, ("male", "m", "men", "man"))

    if female_col is None or male_col is None:
        print(
            "\nCould not automatically identify female/male columns. "
            f"Found sex labels: {pivot_mean.columns.tolist()}"
        )
    else:
        comparison = pivot_mean.copy()
        comparison["female_minus_male"] = comparison[female_col] - comparison[male_col]

        print("\nFemale minus male mean RHR by age group:")
        print(comparison[["female_minus_male"]].round(2).to_string())

        women_higher = comparison[comparison["female_minus_male"] > 0][["female_minus_male"]]
        men_higher = comparison[comparison["female_minus_male"] < 0][["female_minus_male"]]

        print("\nAge groups where women have higher mean RHR than men:")
        print(women_higher.round(2).to_string() if not women_higher.empty else "None")

        print("\nAge groups where men have higher mean RHR than women:")
        print(men_higher.round(2).to_string() if not men_higher.empty else "None")

    print_age_range_summary(
        age_sex_summary,
        start_age=35,
        end_age=50,
        title="8. Specific check: age groups from 35 to 50",
    )

    print_age_range_summary(
        age_sex_summary,
        start_age=65,
        end_age=79,
        title="9. Specific check: age groups from 65 to 79",
    )

    print_section("10. Simple mean RHR trend by sex")
    for sex_value in sorted(df["sex"].dropna().unique()):
        sex_trend = df[df["sex"] == sex_value].groupby("age_group")["rhr"].mean().round(2)
        print(f"\nSex = {sex_value}")
        print(sex_trend.to_string())


def main() -> None:
    args = parse_args()
    data_dir = args.data_dir.expanduser().resolve()

    metadata = load_metadata(data_dir)
    clinical_df = build_clinical_dataframe(data_dir, metadata)
    print_writeup_checks(clinical_df, min_group_size=args.min_group_size)


if __name__ == "__main__":
    main()
