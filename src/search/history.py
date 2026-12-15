"""History storage and retrieval for per-account searches."""

import os
from ..accounts.settings import UNREADABLE, _read_json, _write_json
from datetime import datetime


class HistoryManager:
    """
    Manages the history of search queries for a single account.
    Each instance is bound to a specific history.json file path.
    """

    def __init__(self, history_file, logger=None):
        """
        Args:
            history_file (str): Absolute path to this account's history.json.
            logger (callable, optional): Logging function.
        """

        self.history_file = history_file
        self._logger = logger

    def _log(self, message):
        if self._logger:
            self._logger(message)

    def get_history(self):
        """
        Retrieve the search history from the JSON file.
        Returns an empty list if the file is missing or unreadable.
        """

        if (
            not os.path.exists(self.history_file)
            or os.path.getsize(self.history_file) == 0
        ):
            return []

        history = _read_json(self.history_file, [])
        if history is UNREADABLE:
            return []
        if not isinstance(history, list):
            self._log(
                "[ERROR] History file was unreadable or damaged. Starting with a fresh one."
            )
            self.save_history([])
            return []
        return history

    def save_history(self, history_list):
        """
        Save the search history to a JSON file atomically via a temp file.

        Args:
            history_list (list): The list of search records to save.
        """
        _write_json(self.history_file, history_list)

    def add_to_history(self, query_text, status):
        """
        Append a search record with the current date, time, query, and status.

        Args:
            query_text (str): The search query text.
            status (str): The status of the search.
        """

        now = datetime.now()
        current_date = now.strftime("%m-%d-%Y")
        current_time = now.strftime("%H:%M:%S")

        new_record = {
            "date": current_date,
            "time": current_time,
            "query": query_text,
            "status": status,
        }

        history_list = self.get_history()
        history_list.append(new_record)
        self.save_history(history_list)
