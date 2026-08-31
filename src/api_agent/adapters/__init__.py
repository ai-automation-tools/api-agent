from api_agent.adapters.base import APIAdapter
from api_agent.adapters.frankfurter import FrankfurterAdapter
from api_agent.adapters.nominatim import NominatimAdapter
from api_agent.adapters.nvd import NvdAdapter
from api_agent.adapters.openlibrary import OpenLibraryAdapter
from api_agent.adapters.openmeteo import OpenMeteoAdapter
from api_agent.adapters.restcountries import RestCountriesAdapter
from api_agent.adapters.secedgar import SecEdgarAdapter
from api_agent.adapters.worldbank import WorldBankAdapter

ADAPTERS: dict[str, type[APIAdapter]] = {
    "frankfurter": FrankfurterAdapter,
    "nominatim": NominatimAdapter,
    "nvd": NvdAdapter,
    "openlibrary": OpenLibraryAdapter,
    "openmeteo": OpenMeteoAdapter,
    "restcountries": RestCountriesAdapter,
    "secedgar": SecEdgarAdapter,
    "worldbank": WorldBankAdapter,
}

__all__ = ["ADAPTERS", "APIAdapter"]

