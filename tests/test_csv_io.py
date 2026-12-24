import pytest

from src.csv_io import parse_customer_csv


def test_import_accepts_case_insensitive_headers(tmp_path):
    path = tmp_path / "customers.csv"
    path.write_text("arrival,SERVICE,Priority\n0,5,2\n2,3,1\n", encoding="utf-8")

    assert parse_customer_csv(path) == [(0, 5, 2), (2, 3, 1)]


def test_import_rejects_missing_header_without_returning_partial_rows(tmp_path):
    path = tmp_path / "customers.csv"
    path.write_text("Arrival,Service\n0,5\n2,3\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Priority"):
        parse_customer_csv(path)


def test_import_rejects_negative_arrival(tmp_path):
    path = tmp_path / "customers.csv"
    path.write_text("Arrival,Service,Priority\n-1,5,2\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Arrival"):
        parse_customer_csv(path)


@pytest.mark.parametrize("service", ["0", "-1", "1.5"])
def test_import_rejects_invalid_service(tmp_path, service):
    path = tmp_path / "customers.csv"
    path.write_text(
        f"Arrival,Service,Priority\n0,{service},2\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Service"):
        parse_customer_csv(path)


def test_import_rejects_non_integer_priority(tmp_path):
    path = tmp_path / "customers.csv"
    path.write_text("Arrival,Service,Priority\n0,5,high\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Priority"):
        parse_customer_csv(path)
