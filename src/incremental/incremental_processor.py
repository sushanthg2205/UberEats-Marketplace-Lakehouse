
import pandas as pd

from src.incremental.checkpoint_manager import CheckpointManager


class IncrementalProcessor:
    """Processes records newer than the saved checkpoint."""

    def __init__(
        self,
        checkpoint_manager: CheckpointManager | None = None
    ):
        self.checkpoint_manager = (
            checkpoint_manager or CheckpointManager()
        )

    def process_incremental(
        self,
        dataframe: pd.DataFrame,
        pipeline_name: str,
        tracking_column: str
    ) -> pd.DataFrame:

        if tracking_column not in dataframe.columns:
            raise ValueError(
                f"Tracking column '{tracking_column}' not found."
            )

        checkpoint = self.checkpoint_manager.get_checkpoint(
            pipeline_name
        )

        if checkpoint is None:
            print(
                f"No checkpoint found for {pipeline_name}. "
                "Processing all records."
            )
            return dataframe.copy()

        last_value = checkpoint["last_processed_value"]

        incremental_data = dataframe[
            dataframe[tracking_column].astype(str) > str(last_value)
        ].copy()

        print(
            f"Pipeline: {pipeline_name}\n"
            f"Previous checkpoint: {last_value}\n"
            f"New records found: {len(incremental_data)}"
        )

        return incremental_data

    def commit_checkpoint(
        self,
        dataframe: pd.DataFrame,
        pipeline_name: str,
        tracking_column: str
    ):

        if dataframe.empty:
            print("No new records. Checkpoint unchanged.")
            return

        if tracking_column not in dataframe.columns:
            raise ValueError(
                f"Tracking column '{tracking_column}' not found."
            )

        last_value = dataframe[tracking_column].max()

        self.checkpoint_manager.update_checkpoint(
            pipeline_name=pipeline_name,
            last_processed_value=last_value,
            records_processed=len(dataframe)
        )

        print(
            f"Checkpoint updated for {pipeline_name}: {last_value}"
        )
