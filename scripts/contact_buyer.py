#!/usr/bin/env python3
"""Send the buyer of an order a message through eBay (Trading API AddMemberMessageAAQToPartner).

Usage (or run the "Message buyer" workflow):
    PYTHONPATH=src python scripts/contact_buyer.py 14-15551-44144 "Subject" "Body text"
"""
from __future__ import annotations

import argparse
import re
from html import escape

from ebay_automation.config import load_config
from ebay_automation.ebay_auth import get_user_access_token
from ebay_automation.ebay_client import EbayClient

from respond_best_offer import call


def message_xml(item_id: str, buyer: str, subject: str, body: str) -> str:
    return (
        f"<ItemID>{escape(item_id)}</ItemID><MemberMessage>"
        f"<Subject>{escape(subject[:100])}</Subject><Body>{escape(body[:2000])}</Body>"
        "<QuestionType>General</QuestionType>"
        f"<RecipientID>{escape(buyer)}</RecipientID></MemberMessage>"
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("order_id")
    parser.add_argument("subject")
    parser.add_argument("body")
    args = parser.parse_args()
    config = load_config()
    order = EbayClient(config)._request("GET", f"/sell/fulfillment/v1/order/{args.order_id}").json()
    buyer = order["buyer"]["username"]
    item_id = order["lineItems"][0]["legacyItemId"]
    out = call(get_user_access_token(config), "AddMemberMessageAAQToPartner",
               message_xml(item_id, buyer, args.subject, args.body.replace("\\n", "\n")))
    ack = re.search(r"<Ack>(\w+)</Ack>", out)
    print(f"Message to buyer on item {item_id}: {ack.group(1) if ack else out[:500]}")
    if not ack or ack.group(1) not in ("Success", "Warning"):
        raise SystemExit(out[:800])


if __name__ == "__main__":
    main()
