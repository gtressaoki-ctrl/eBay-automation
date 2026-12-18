#!/usr/bin/env python3
"""Mark an eBay order shipped with a tracking number (Fulfillment API).

Usage (or run the "Mark order shipped" workflow):
    PYTHONPATH=src python scripts/mark_shipped.py 14-15551-44144 LX342577852JP --carrier JapanPost
"""
from __future__ import annotations

import argparse

from ebay_automation.config import load_config
from ebay_automation.ebay_client import EbayClient


def mark_shipped(ebay: EbayClient, order_id: str, tracking: str, carrier: str) -> str:
    order = ebay._request("GET", f"/sell/fulfillment/v1/order/{order_id}").json()
    if order.get("orderFulfillmentStatus") == "FULFILLED":
        print(f"Order {order_id} is already marked shipped")
        return ""
    line_items = [{"lineItemId": i["lineItemId"], "quantity": i["quantity"]} for i in order["lineItems"]]
    fulfillment_id = ebay.create_shipping_fulfillment(order_id, line_items, tracking, carrier)
    print(f"Order {order_id} marked shipped: {carrier} {tracking} (fulfillment {fulfillment_id})")
    return fulfillment_id


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("order_id")
    parser.add_argument("tracking")
    parser.add_argument("--carrier", default="JapanPost")
    args = parser.parse_args()
    mark_shipped(EbayClient(load_config()), args.order_id, args.tracking, args.carrier)


if __name__ == "__main__":
    main()
