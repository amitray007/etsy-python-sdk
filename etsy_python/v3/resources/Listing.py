import warnings
from dataclasses import dataclass
from typing import Optional, List, Dict, Any, Union

from etsy_python.v3.common.Utils import join_ids, warn_removed_legacy_param
from etsy_python.v3.enums.Listing import Includes, State, SortOn, SortOrder
from etsy_python.v3.exceptions.RequestException import RequestException
from etsy_python.v3.models.Listing import (
    CreateDraftListingRequest,
    UpdateListingPersonalizationRequest,
    UpdateListingPropertyRequest,
    UpdateListingRequest,
)
from etsy_python.v3.resources.enums.Request import Method
from etsy_python.v3.resources.Session import EtsyClient
from etsy_python.v3.resources.Response import Response


@dataclass
class ListingResource:
    session: EtsyClient

    def create_draft_listing(
        self,
        shop_id: int,
        listing: CreateDraftListingRequest,
        legacy: Optional[bool] = None,
    ) -> Union[Response, RequestException]:
        if legacy is not None:
            warn_removed_legacy_param("createDraftListing")
        endpoint = f"/shops/{shop_id}/listings"
        return self.session.make_request(
            endpoint, method=Method.POST, payload=listing
        )

    def get_listings_by_shop(
        self,
        shop_id: int,
        state: State = State.ACTIVE,
        limit: Optional[int] = 25,
        offset: Optional[int] = 0,
        sort_on: SortOn = SortOn.CREATED,
        sort_order: SortOrder = SortOrder.DESC,
        includes: Optional[List[Includes]] = None,
        legacy: Optional[bool] = None,
    ) -> Union[Response, RequestException]:
        if legacy is not None:
            warn_removed_legacy_param("getListingsByShop")
        endpoint = f"/shops/{shop_id}/listings"
        query_params: Dict[str, Any] = {
            "state": state.value,
            "limit": limit,
            "offset": offset,
            "sort_on": sort_on.value,
            "sort_order": sort_order.value,
            "includes": ",".join(list(map(lambda inc: inc.value, includes)))
            if includes is not None
            else None,
        }
        return self.session.make_request(endpoint, query_params=query_params)

    def delete_listing(self, listing_id: int) -> Union[Response, RequestException]:
        endpoint = f"/listings/{listing_id}"
        return self.session.make_request(endpoint, method=Method.DELETE)

    def get_listing(
        self,
        listing_id: int,
        includes: Optional[List[Includes]] = None,
        language: Optional[str] = None,
        legacy: Optional[bool] = None,
        allow_suggested_title: Optional[bool] = None,
    ) -> Union[Response, RequestException]:
        if legacy is not None:
            warn_removed_legacy_param("getListing")
        endpoint = f"/listings/{listing_id}"
        query_params: Dict[str, Any] = {
            "includes": ",".join(list(map(lambda inc: inc.value, includes)))
            if includes is not None
            else None,
            "language": language,
            "allow_suggested_title": allow_suggested_title,
        }
        return self.session.make_request(endpoint, query_params=query_params)

    def find_all_listings_active(
        self,
        limit: int = 25,
        offset: int = 0,
        keywords: Optional[str] = None,
        sort_on: SortOn = SortOn.CREATED,
        sort_order: SortOrder = SortOrder.DESC,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        taxonomy_id: Optional[int] = None,
        shop_location: Optional[str] = None,
        is_safe: Optional[bool] = None,
        legacy: Optional[bool] = None,
        buyer_country: Optional[str] = None,
        currency: Optional[str] = None,
    ) -> Union[Response, RequestException]:
        if legacy is not None:
            warn_removed_legacy_param("findAllListingsActive")
        endpoint = "/listings/active"
        query_params: Dict[str, Any] = {
            "limit": limit,
            "offset": offset,
            "keywords": keywords,
            "sort_on": sort_on.value,
            "sort_order": sort_order.value,
            "min_price": min_price,
            "max_price": max_price,
            "taxonomy_id": taxonomy_id,
            "shop_location": shop_location,
            "is_safe": is_safe,
            "buyer_country": buyer_country,
            "currency": currency,
        }
        return self.session.make_request(endpoint, query_params=query_params)

    def find_all_active_listings_by_shop(
        self,
        shop_id: int,
        limit: Optional[int] = 25,
        sort_on: SortOn = SortOn.CREATED,
        sort_order: SortOrder = SortOrder.DESC,
        offset: Optional[int] = 0,
        keywords: Optional[str] = None,
        legacy: Optional[bool] = None,
    ) -> Union[Response, RequestException]:
        if legacy is not None:
            warn_removed_legacy_param("findAllActiveListingsByShop")
        endpoint = f"/shops/{shop_id}/listings/active"
        query_params: Dict[str, Any] = {
            "limit": limit,
            "sort_on": sort_on.value,
            "sort_order": sort_order.value,
            "offset": offset,
            "keywords": keywords,
        }
        return self.session.make_request(endpoint, query_params=query_params)

    def get_listings_by_listing_ids(
        self,
        listing_ids: List[int],
        includes: Optional[List[Includes]] = None,
        legacy: Optional[bool] = None,
        buyer_country: Optional[str] = None,
        currency: Optional[str] = None,
    ) -> Union[Response, RequestException]:
        endpoint = "/listings/batch"
        query_params: Dict[str, Any] = {
            "listing_ids": join_ids("listing_ids", listing_ids),
            "includes": ",".join(list(map(lambda inc: inc.value, includes)))
            if includes is not None
            else None,
            "buyer_country": buyer_country,
            "currency": currency,
        }
        if legacy is not None:
            warn_removed_legacy_param("getListingsByListingIds")
        return self.session.make_request(endpoint, query_params=query_params)

    def get_listings_by_listings_ids(
        self,
        listing_ids: List[int],
        includes: Optional[List[Includes]] = None,
        legacy: Optional[bool] = None,
    ) -> Union[Response, RequestException]:
        """Deprecated: use get_listings_by_listing_ids instead."""
        warnings.warn(
            "get_listings_by_listings_ids is deprecated, use get_listings_by_listing_ids",
            DeprecationWarning,
            stacklevel=2,
        )
        join_ids("listing_ids", listing_ids)  # validate before the warning, as the canonical method does
        if legacy is not None:
            warn_removed_legacy_param("getListingsByListingIds")
        return self.get_listings_by_listing_ids(listing_ids, includes)

    def get_listings_inventory_by_listing_ids(
        self, listing_ids: List[int]
    ) -> Union[Response, RequestException]:
        endpoint = "/listings/batch/inventory"
        query_params: Dict[str, Any] = {
            "listing_ids": join_ids("listing_ids", listing_ids),
        }
        return self.session.make_request(endpoint, query_params=query_params)

    def get_listings_shipping_by_listing_ids(
        self, listing_ids: List[int]
    ) -> Union[Response, RequestException]:
        endpoint = "/listings/batch/shipping"
        query_params: Dict[str, Any] = {
            "listing_ids": join_ids("listing_ids", listing_ids),
        }
        return self.session.make_request(endpoint, query_params=query_params)

    def get_featured_listings_by_shop(
        self, shop_id: int, limit: int = 25, offset: int = 0,
        legacy: Optional[bool] = None,
    ) -> Union[Response, RequestException]:
        if legacy is not None:
            warn_removed_legacy_param("getFeaturedListingsByShop")
        endpoint = f"/shops/{shop_id}/listings/featured"
        query_params: Dict[str, Any] = {"limit": limit, "offset": offset}
        return self.session.make_request(endpoint, query_params=query_params)

    def delete_listing_property(
        self, shop_id: int, listing_id: int, property_id: int
    ) -> Union[Response, RequestException]:
        endpoint = f"/shops/{shop_id}/listings/{listing_id}/properties/{property_id}"
        return self.session.make_request(endpoint, method=Method.DELETE)

    def update_listing_property(
        self,
        shop_id: int,
        listing_id: int,
        property_id: int,
        listing_property: UpdateListingPropertyRequest,
    ) -> Union[Response, RequestException]:
        endpoint = f"/shops/{shop_id}/listings/{listing_id}/properties/{property_id}"
        return self.session.make_request(
            endpoint, method=Method.PUT, payload=listing_property
        )

    def get_listing_property(
        self, listing_id: int, property_id: int
    ) -> Union[Response, RequestException]:
        endpoint = f"/listings/{listing_id}/properties/{property_id}"
        return self.session.make_request(endpoint)

    def get_listing_properties(
        self, shop_id: int, listing_id: int
    ) -> Union[Response, RequestException]:
        endpoint = f"/shops/{shop_id}/listings/{listing_id}/properties"
        return self.session.make_request(endpoint)

    def update_listing(
        self, shop_id: int, listing_id: int, listing: UpdateListingRequest,
        legacy: Optional[bool] = None,
    ) -> Union[Response, RequestException]:
        if legacy is not None:
            warn_removed_legacy_param("updateListing")
        endpoint = f"/shops/{shop_id}/listings/{listing_id}"
        return self.session.make_request(
            endpoint, method=Method.PATCH, payload=listing
        )

    def get_listings_by_shop_receipt(
        self, shop_id: int, receipt_id: int, limit: int = 25, offset: int = 0,
        legacy: Optional[bool] = None,
    ) -> Union[Response, RequestException]:
        if legacy is not None:
            warn_removed_legacy_param("getListingsByShopReceipt")
        endpoint = f"/shops/{shop_id}/receipts/{receipt_id}/listings"
        query_params: Dict[str, Any] = {"limit": limit, "offset": offset}
        return self.session.make_request(endpoint, query_params=query_params)

    def get_listings_by_shop_return_policy(
        self, shop_id: int, return_policy_id: int,
        legacy: Optional[bool] = None,
    ) -> Union[Response, RequestException]:
        if legacy is not None:
            warn_removed_legacy_param("getListingsByShopReturnPolicy")
        endpoint = f"/shops/{shop_id}/policies/return/{return_policy_id}/listings"
        return self.session.make_request(endpoint)

    def get_listings_by_shop_section_id(
        self,
        shop_id: int,
        shop_section_ids: List[int],
        limit: int = 25,
        offset: int = 0,
        sort_on: SortOn = SortOn.CREATED,
        sort_order: SortOrder = SortOrder.DESC,
        legacy: Optional[bool] = None,
    ) -> Union[Response, RequestException]:
        """Get listings in the given shop sections.

        Raises ``ValueError`` if ``shop_section_ids`` is empty and
        ``TypeError`` if it is a string, before any request is sent.
        """
        endpoint = f"/shops/{shop_id}/shop-sections/listings"
        query_params: Dict[str, Any] = {
            "shop_section_ids": join_ids("shop_section_ids", shop_section_ids),
            "limit": limit,
            "offset": offset,
            "sort_on": sort_on.value,
            "sort_order": sort_order.value,
        }
        if legacy is not None:
            warn_removed_legacy_param("getListingsByShopSectionId")
        return self.session.make_request(endpoint, query_params=query_params)

    def get_listing_personalization(
        self, listing_id: int
    ) -> Union[Response, RequestException]:
        endpoint = f"/listings/{listing_id}/personalization"
        return self.session.make_request(endpoint)

    def update_listing_personalization(
        self,
        shop_id: int,
        listing_id: int,
        personalization: UpdateListingPersonalizationRequest,
        supports_multiple_personalization_questions: Optional[bool] = None,
    ) -> Union[Response, RequestException]:
        endpoint = f"/shops/{shop_id}/listings/{listing_id}/personalization"
        return self.session.make_request(
            endpoint, method=Method.POST, payload=personalization,
            query_params={"supports_multiple_personalization_questions": supports_multiple_personalization_questions},
        )

    def delete_listing_personalization(
        self, shop_id: int, listing_id: int
    ) -> Union[Response, RequestException]:
        endpoint = f"/shops/{shop_id}/listings/{listing_id}/personalization"
        return self.session.make_request(endpoint, method=Method.DELETE)
