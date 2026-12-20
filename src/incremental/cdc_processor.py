
import pandas as pd


class CDCProcessor:
    """
    Detects and applies INSERT, UPDATE and DELETE operations.
    """

    def detect_changes(
        self,
        source_df: pd.DataFrame,
        target_df: pd.DataFrame,
        primary_key: str
    ):

        if primary_key not in source_df.columns:
            raise ValueError(f"Primary key '{primary_key}' missing from source.")

        if primary_key not in target_df.columns:
            raise ValueError(f"Primary key '{primary_key}' missing from target.")

        if source_df[primary_key].duplicated().any():
            raise ValueError("Duplicate primary keys in source.")

        if target_df[primary_key].duplicated().any():
            raise ValueError("Duplicate primary keys in target.")

        source = source_df.set_index(primary_key)
        target = target_df.set_index(primary_key)

        source_ids = set(source.index)
        target_ids = set(target.index)

        inserted_ids = source_ids - target_ids
        deleted_ids = target_ids - source_ids
        common_ids = source_ids & target_ids

        inserted = (
            source.loc[list(inserted_ids)].reset_index()
            if inserted_ids else source_df.iloc[0:0].copy()
        )

        deleted = (
            target.loc[list(deleted_ids)].reset_index()
            if deleted_ids else target_df.iloc[0:0].copy()
        )

        updated_records = []

        for record_id in common_ids:
            source_record = source.loc[record_id]
            target_record = target.loc[record_id]

            changed = False

            for column in source.columns:
                source_value = source_record[column]
                target_value = target_record[column]

                if pd.isna(source_value) and pd.isna(target_value):
                    continue

                if pd.isna(source_value) or pd.isna(target_value):
                    changed = True
                    break

                if source_value != target_value:
                    changed = True
                    break

            if changed:
                record = source_record.to_dict()
                record[primary_key] = record_id
                updated_records.append(record)

        updated = pd.DataFrame(
            updated_records,
            columns=source_df.columns
        )

        return {
            "inserts": inserted,
            "updates": updated,
            "deletes": deleted
        }

    def apply_changes(
        self,
        source_df: pd.DataFrame,
        target_df: pd.DataFrame,
        primary_key: str
    ) -> pd.DataFrame:
        """
        Applies detected changes and returns the updated target.
        """

        changes = self.detect_changes(
            source_df,
            target_df,
            primary_key
        )

        updated_target = target_df.copy()

        # Remove deleted records.
        deleted_ids = changes["deletes"][primary_key].tolist()

        updated_target = updated_target[
            ~updated_target[primary_key].isin(deleted_ids)
        ]

        # Replace existing records with their latest source values.
        updated_ids = changes["updates"][primary_key].tolist()

        updated_target = updated_target[
            ~updated_target[primary_key].isin(updated_ids)
        ]

        # Add updated and inserted records.
        updated_target = pd.concat(
            [
                updated_target,
                changes["updates"],
                changes["inserts"]
            ],
            ignore_index=True
        )

        return updated_target.reset_index(drop=True)
