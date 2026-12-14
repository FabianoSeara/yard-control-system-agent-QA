import pytest

import database
import operations


@pytest.fixture(autouse=True)
def setup_database():
    # Create a tables before each test
    database.create_table()
    yield


def test_register_and_search_container():
    operations.register_container("TEST123", "40ft", "Client A", "A", "01", "1")
    result = operations.search_container("TEST123")
    assert result is not None
    assert result["container_number"] == "TEST123"
    assert result["status"] == "Waiting"


def test_update_status():
    operations.register_container("TEST456", "20ft", "Client B", "B", "02", "2")
    operations.update_status("TEST456", "Stored")
    result = operations.search_container("TEST456")
    assert result["status"] == "Stored"


def test_update_position():
    operations.register_container("TEST789", "40ft", "Client C", "C", "03", "3")
    operations.update_position("TEST789", "D", "04", "4")
    result = operations.search_container("TEST789")
    assert result["block"] == "D"
    assert result["row"] == "04"
    assert result["tier"] == "4"
