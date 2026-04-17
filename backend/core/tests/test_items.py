from unittest.mock import patch, MagicMock
from django.db import transaction

from backend.core.tests.factories import ItemFactory


def test_create_item_signal(transactional_db, user):
    mock_response = MagicMock()
    mock_response.response = "This is a test description"

    with patch(
        "backend.core.services.ollama.OllamaApi.generate", return_value=mock_response
    ):
        # Create the item in a transaction block
        with transaction.atomic():
            item = ItemFactory(description="Brown shorts", user=user)

        # Explicitly commit the transaction to trigger `on_commit()`
        transaction.commit()
        # Refresh the item to check task results
        item.refresh_from_db()
        assert item.celery_task_uuid is not None
        assert item.result == "This is a test description"
