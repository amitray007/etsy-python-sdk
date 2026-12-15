"""Etsy removed `legacy` from the last 13 operations that had it (2026-12 spec).

Each method keeps the kwarg for backward compatibility, emits a FutureWarning
on any explicit value, and never forwards it.
"""
import warnings
from unittest.mock import MagicMock

import pytest

from etsy_python.v3.exceptions.RequestException import RequestException
from etsy_python.v3.resources.Listing import ListingResource
from etsy_python.v3.resources.ListingOffering import ListingOfferingResource
from etsy_python.v3.resources.ListingProduct import ListingProductResource
from etsy_python.v3.resources.Receipt import ReceiptResource
from etsy_python.v3.resources.ReceiptTransactions import ReceiptTransactionsResource
from etsy_python.v3.resources.Response import Response
from tests.conftest import (
    MOCK_LISTING_ID,
    MOCK_OFFERING_ID,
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
    with pytest.warns(FutureWarning, match=rf"from {operation_id} by Etsy"):
        getattr(resource, method_name)(*args, legacy=legacy_value)

    assert "legacy" not in sent_query_params(mock_session)


@pytest.mark.parametrize("resource_cls,method_name,operation_id,args", CASES, ids=IDS)
def test_no_warning_when_legacy_omitted(
    mock_session, resource_cls, method_name, operation_id, args
):
    mock_session.make_request.return_value = Response(200, {})
    resource = resource_cls(session=mock_session)

    with warnings.catch_warnings():
        warnings.simplefilter("error")
        getattr(resource, method_name)(*args)

    assert "legacy" not in sent_query_params(mock_session)


@pytest.mark.parametrize(
    "resource_cls,alias_name,operation_id,args",
    [
        (ListingResource, "get_listings_by_listings_ids", "getListingsByListingIds", ([111],)),
        (ReceiptTransactionsResource, "get_shop_receipt_transaction_by_shop", "getShopReceiptTransactionsByShop", (MOCK_SHOP_ID,)),
    ],
)
def test_alias_legacy_warning_points_at_caller(
    mock_session, resource_cls, alias_name, operation_id, args
):
    mock_session.make_request.return_value = Response(200, {})
    resource = resource_cls(session=mock_session)

    with warnings.catch_warnings(record=True) as record:
        warnings.simplefilter("always")
        getattr(resource, alias_name)(*args, legacy=True)

    legacy_warnings = [w for w in record if f"from {operation_id} by Etsy" in str(w.message)]
    assert len(legacy_warnings) == 1
    assert legacy_warnings[0].filename == __file__
    assert "legacy" not in sent_query_params(mock_session)


def test_removed_get_listing_offering_drops_legacy(mock_session):
    mock_session.make_request.return_value = Response(200, {})
    with pytest.warns(DeprecationWarning):
        resource = ListingOfferingResource(session=mock_session)

    with pytest.warns(FutureWarning, match=r"from getListingOffering by Etsy"):
        resource.get_listing_offering(
            MOCK_LISTING_ID, MOCK_PRODUCT_ID, MOCK_OFFERING_ID, legacy=False
        )

    assert "legacy" not in sent_query_params(mock_session)


@pytest.mark.parametrize(
    "method_name,args",
    [
        ("get_listings_by_listing_ids", ([],)),
        ("get_listings_by_listings_ids", ([],)),
        ("get_listings_by_shop_section_id", (MOCK_SHOP_ID, [])),
    ],
)
def test_no_legacy_warning_when_id_validation_fails(mock_session, method_name, args):
    resource = ListingResource(session=mock_session)

    with warnings.catch_warnings(record=True) as record:
        warnings.simplefilter("always")
        with pytest.raises(ValueError):
            getattr(resource, method_name)(*args, legacy=True)

    assert not [w for w in record if issubclass(w.category, FutureWarning)]
    mock_session.make_request.assert_not_called()


def test_get_listing_offering_404_explains_removal(mock_session):
    mock_session.make_request.side_effect = RequestException(code=404, error="Not Found")
    with pytest.warns(DeprecationWarning):
        resource = ListingOfferingResource(session=mock_session)

    with pytest.warns(DeprecationWarning), pytest.raises(RequestException) as exc_info:
        resource.get_listing_offering(MOCK_LISTING_ID, MOCK_PRODUCT_ID, MOCK_OFFERING_ID)

    assert exc_info.value.code == 404
    assert "no longer exists" in exc_info.value.error_description


def test_get_listing_offering_other_errors_pass_through(mock_session):
    original = RequestException(code=500, error="Server Error")
    mock_session.make_request.side_effect = original
    with pytest.warns(DeprecationWarning):
        resource = ListingOfferingResource(session=mock_session)

    with pytest.warns(DeprecationWarning), pytest.raises(RequestException) as exc_info:
        resource.get_listing_offering(MOCK_LISTING_ID, MOCK_PRODUCT_ID, MOCK_OFFERING_ID)

    assert exc_info.value is original
