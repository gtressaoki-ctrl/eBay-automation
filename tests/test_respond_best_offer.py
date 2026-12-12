import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "respond_best_offer", Path(__file__).resolve().parent.parent / "scripts" / "respond_best_offer.py"
)
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)


def test_parses_pending_offers_only():
    xml = (
        "<BestOfferArray><BestOffer><BestOfferID>11</BestOfferID>"
        '<Price currencyID="USD">59.0</Price><Status>Pending</Status></BestOffer>'
        "<BestOffer><BestOfferID>12</BestOfferID>"
        '<Price currencyID="USD">40.0</Price><Status>Declined</Status></BestOffer></BestOfferArray>'
    )
    assert mod.active_offers(xml) == [("11", 59.0)]
