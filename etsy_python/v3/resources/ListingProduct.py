from dataclasses import dataclass
from typing import Optional, Union

from etsy_python.v3.common.Utils import warn_removed_legacy_param
from etsy_python.v3.exceptions.RequestException import RequestException
from etsy_python.v3.resources.Session import EtsyClient
from etsy_python.v3.resources.Response import Response


@dataclass
class ListingProductResource:
    session: EtsyClient

    def get_listing_product(
        self, listing_id: int, product_id: int,
        legacy: Optional[bool] = None,
    ) -> Union[Response, RequestException]:
        if legacy is not None:
            warn_removed_legacy_param("getListingProduct")
        endpoint = f"/listings/{listing_id}/inventory/products/{product_id}"
        return self.session.make_request(endpoint)
