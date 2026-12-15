"""Etsy removed `legacy` from the last 13 operations that had it (2026-12 spec).

Each method keeps the kwarg for backward compatibility, warns on any explicit
value, and never forwards it.
"""
import warnings
from unittest.mock import MagicMock

import pytest

from etsy_python.v3.resources.Listing import ListingResource
from etsy_python.v3.resources.ListingProduct import ListingProductResource
from etsy_python.v3.resources.Receipt import ReceiptResource
from etsy_python.v3.resources.ReceiptTransactions import ReceiptTransactionsResource
from etsy_python.v3.resources.Response import Response
from tests.conftest import (
    MOCK_LISTING_ID,
    MOCK_PRODUCT_ID,
    MOCK_RECEIPT_ID,
    MOCK_RETURN_POLICY_ID,
    MOCK_SHOP_ID,
)

PAYLOAD = MagicMock()

CASES = [
    (ReceiptResource, "get_shop_receipt", "getShopReceipt", (MOCK_SHOP_ID, MOCK_RECEIPT_ID)),
    (ReceiptResource, "update_shop_receipt", "updateShopReceipt", (MOCK_SHOP_ID, MOCK_RECEIPT_ID, PAYLOAD)),
    (ReceiptResource, "get_shop_receipts", "getShopReceipts", (MOCK_SHOP_ID,)),
    (ReceiptResource, "create_receipt_shipment", "createReceiptShipment", (MOCK_SHOP_ID, MOCK_RECEIPT_ID, PAYLOAD)),
    (ReceiptTransactionsResource, "get_shop_receipt_transactions_by_listing", "getShopReceiptTransactionsByListing", (MOCK_SHOP_ID, MOCK_LISTING_ID)),
    (ReceiptTransactionsResource, "get_shop_receipt_transactions_by_receipt", "getShopReceiptTransactionsByReceipt", (MOCK_SHOP_ID, MOCK_RECEIPT_ID)),
    (ReceiptTransactionsResource, "get_shop_receipt_transactions_by_shop", "getShopReceiptTransactionsByShop", (MOCK_SHOP_ID,)),
    (ListingResource, "get_listings_by_listing_ids", "getListingsByListingIds", ([111],)),
    (ListingResource, "get_featured_listings_by_shop", "getFeaturedListingsByShop", (MOCK_SHOP_ID,)),
    (ListingResource, "get_listings_by_shop_receipt", "getListingsByShopReceipt", (MOCK_SHOP_ID, MOCK_RECEIPT_ID)),
    (ListingResource, "get_listings_by_shop_return_policy", "getListingsByShopReturnPolicy", (MOCK_SHOP_ID, MOCK_RETURN_POLICY_ID)),
    (ListingResource, "get_listings_by_shop_section_id", "getListingsByShopSectionId", (MOCK_SHOP_ID, [1])),
    (ListingProductResource, "get_listing_product", "getListingProduct", (MOCK_LISTING_ID, MOCK_PRODUCT_ID)),
]
IDS = [case[2] for case in CASES]


def sent_query_params(mock_session) -> dict:
    return mock_session.make_request.call_args[1].get("query_params") or {}


@pytest.mark.parametrize("legacy_value", [True, False])
@pytest.mark.parametrize("resource_cls,method_name,operation_id,args", CASES, ids=IDS)
def test_legacy_warns_and_is_not_sent(
    mock_session, resource_cls, method_name, operation_id, args, legacy_value
):
    mock_session.make_request.return_value = Response(200, {})
    resource = resource_cls(session=mock_session)

    # Anchored: a bare op id can prefix a sibling (getShopReceipt / getShopReceipts).
    with pytest.warns(DeprecationWarning, match=rf"from {operation_id} by Etsy"):
        getattr(resource, method_name)(*args, legacy=legacy_value)

    assert "legacy" not in sent_query_params(mock_session)


@pytest.mark.parametrize("resource_cls,method_name,operation_id,args", CASES, ids=IDS)
def test_no_warning_when_legacy_omitted(
    mock_session, resource_cls, method_name, operation_id, args
):
    mock_session.make_request.return_value = Response(200, {})
    resource = resource_cls(session=mock_session)

    with warnings.catch_warnings():
        warnings.simplefilter("error", DeprecationWarning)
        getattr(resource, method_name)(*args)

    assert "legacy" not in sent_query_params(mock_session)
