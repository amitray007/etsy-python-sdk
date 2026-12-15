import warnings
from dataclasses import dataclass
from typing import Optional, Union

from etsy_python.v3.common.Utils import warn_removed_legacy_param
from etsy_python.v3.exceptions.RequestException import RequestException
from etsy_python.v3.resources.Session import EtsyClient
from etsy_python.v3.resources.Response import Response


@dataclass
class ListingOfferingResource:
    session: EtsyClient

    def __post_init__(self) -> None:
        warnings.warn(
            "ListingOfferingResource is deprecated: Etsy removed its only "
            "endpoint, getListingOffering, from the Open API v3 spec. It will "
            "be removed in a future major version.",
            DeprecationWarning,
            stacklevel=3,
        )

    def get_listing_offering(
        self, listing_id: int, product_id: int, product_offering_id: int,
        legacy: Optional[bool] = None,
    ) -> Union[Response, RequestException]:
        """Deprecated: Etsy removed getListingOffering from the Open API v3 spec."""
        warnings.warn(
            "get_listing_offering is deprecated: Etsy removed getListingOffering "
            "from the Open API v3 spec, so the request may fail. It will be "
            "removed in a future major version.",
            DeprecationWarning,
            stacklevel=2,
        )
        if legacy is not None:
            warn_removed_legacy_param("getListingOffering")
        endpoint = f"/listings/{listing_id}/products/{product_id}/offerings/{product_offering_id}"
        try:
            return self.session.make_request(endpoint)
        except RequestException as exc:
            if exc.code != 404:
                raise
            raise RequestException(
                code=exc.code,
                error=exc.error,
                error_description=(
                    "getListingOffering no longer exists in the Etsy Open API v3; "
                    "read offerings from get_listing_product or get_listing_inventory."
                ),
                rate_limits=exc.rate_limits,
            ) from exc
