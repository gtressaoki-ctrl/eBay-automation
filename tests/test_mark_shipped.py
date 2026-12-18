import importlib.util
from pathlib import Path
from unittest.mock import MagicMock

_spec = importlib.util.spec_from_file_location(
    "mark_shipped", Path(__file__).resolve().parent.parent / "scripts" / "mark_shipped.py"
)
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)


def test_marks_all_line_items_shipped():
    ebay = MagicMock()
    ebay._request.return_value.json.return_value = {
        "orderFulfillmentStatus": "NOT_STARTED",
        "lineItems": [{"lineItemId": "L1", "quantity": 1, "title": "x"}],
    }
    ebay.create_shipping_fulfillment.return_value = "F1"
    assert mod.mark_shipped(ebay, "O1", "LX1JP", "JapanPost") == "F1"
    ebay.create_shipping_fulfillment.assert_called_once_with(
        "O1", [{"lineItemId": "L1", "quantity": 1}], "LX1JP", "JapanPost"
    )


def test_skips_already_fulfilled_order():
    ebay = MagicMock()
    ebay._request.return_value.json.return_value = {"orderFulfillmentStatus": "FULFILLED", "lineItems": []}
    assert mod.mark_shipped(ebay, "O1", "LX1JP", "JapanPost") == ""
    ebay.create_shipping_fulfillment.assert_not_called()
