#!/usr/bin/env python3
"""Accept a buyer's Best Offer on one listing (Trading API; REST has no call for this).

Only active offers at or above --min-price are accepted; anything else is
listed and left alone.

Usage (or run the "Respond to best offer" workflow):
    PYTHONPATH=src python scripts/respond_best_offer.py 860208689590 --min-price 59
"""
from __future__ import annotations

import argparse
import re

import requests

from ebay_automation.config import load_config
from ebay_automation.ebay_auth import get_user_access_token

_URL = "https://api.ebay.com/ws/api.dll"


def call(token: str, name: str, body: str) -> str:
    resp = requests.post(
        _URL,
        headers={
            "X-EBAY-API-CALL-NAME": name,
            "X-EBAY-API-SITEID": "0",
            "X-EBAY-API-COMPATIBILITY-LEVEL": "1355",
            "X-EBAY-API-IAF-TOKEN": token,
            "Content-Type": "text/xml",
        },
        data=f'<?xml version="1.0" encoding="utf-8"?><{name}Request xmlns="urn:ebay:apis:eBLBaseComponents">'
        f"{body}</{name}Request>".encode(),
        timeout=30,
    )
    resp.raise_for_status()
    return resp.text


def active_offers(xml: str) -> list[tuple[str, float]]:
    offers = []
    for block in re.findall(r"<BestOffer>(.*?)</BestOffer>", xml, re.S):
        offer_id = re.search(r"<BestOfferID>(\d+)</BestOfferID>", block)
        price = re.search(r"<Price[^>]*>([\d.]+)</Price>", block)
        status = re.search(r"<Status>(\w+)</Status>", block)
        if offer_id and price and (not status or status.group(1) == "Pending"):
            offers.append((offer_id.group(1), float(price.group(1))))
    return offers


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("item_id")
    parser.add_argument("--min-price", type=float, required=True)
    args = parser.parse_args()
    token = get_user_access_token(load_config())
    xml = call(token, "GetBestOffers", f"<ItemID>{args.item_id}</ItemID><BestOfferStatus>Active</BestOfferStatus>")
    if "<Ack>Failure</Ack>" in xml:
        raise SystemExit(f"GetBestOffers failed: {xml[:800]}")
    offers = active_offers(xml)
    print(f"Active offers: {offers}")
    for offer_id, price in offers:
        if price < args.min_price:
            print(f"Left offer {offer_id} (${price:.2f}) alone: under ${args.min_price:.2f}")
            continue
        out = call(
            token,
            "RespondToBestOffer",
            f"<ItemID>{args.item_id}</ItemID><BestOfferID>{offer_id}</BestOfferID><Action>Accept</Action>",
        )
        ack = re.search(r"<Ack>(\w+)</Ack>", out)
        print(f"Accept offer {offer_id} (${price:.2f}): {ack.group(1) if ack else out[:500]}")
        if not ack or ack.group(1) not in ("Success", "Warning"):
            raise SystemExit(out[:800])


if __name__ == "__main__":
    main()
