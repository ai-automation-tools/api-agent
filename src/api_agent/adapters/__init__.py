from api_agent.adapters.base import APIAdapter
from api_agent.adapters.cisakev import CisaKevAdapter
from api_agent.adapters.epss import EpssAdapter
from api_agent.adapters.frankfurter import FrankfurterAdapter
from api_agent.adapters.fred import FredAdapter
from api_agent.adapters.nominatim import NominatimAdapter
from api_agent.adapters.nvd import NvdAdapter
from api_agent.adapters.openlibrary import OpenLibraryAdapter
from api_agent.adapters.openmeteo import OpenMeteoAdapter
from api_agent.adapters.openmeteogeo import OpenMeteoGeocodingAdapter
from api_agent.adapters.osv import OsvAdapter
from api_agent.adapters.restcountries import RestCountriesAdapter
from api_agent.adapters.secedgar import SecEdgarAdapter
from api_agent.adapters.shodan import ShodanAdapter
from api_agent.adapters.usgs import UsgsEarthquakeAdapter
from api_agent.adapters.worldbank import WorldBankAdapter
from api_agent.adapters.zippopotam import ZippopotamAdapter

ADAPTERS: dict[str, type[APIAdapter]] = {
    "cisakev": CisaKevAdapter,
    "epss": EpssAdapter,
    "frankfurter": FrankfurterAdapter,
    "fred": FredAdapter,
    "nominatim": NominatimAdapter,
    "nvd": NvdAdapter,
    "openlibrary": OpenLibraryAdapter,
    "openmeteo": OpenMeteoAdapter,
    "openmeteogeo": OpenMeteoGeocodingAdapter,
    "osv": OsvAdapter,
    "restcountries": RestCountriesAdapter,
    "secedgar": SecEdgarAdapter,
    "shodan": ShodanAdapter,
    "usgs_earthquakes": UsgsEarthquakeAdapter,
    "worldbank": WorldBankAdapter,
    "zippopotam": ZippopotamAdapter,
}

__all__ = ["ADAPTERS", "APIAdapter"]

