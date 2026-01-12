"""Configuration settings for 2dehands.be scraper."""

# Base URL for 2dehands.be
BASE_URL = "https://www.2dehands.be"

# Available categories to scrape
CATEGORIES = {
    # Electronics
    "computers-en-software": "Computers en Software",
    "computers-en-software/windows-laptops": "Windows Laptops",
    "computers-en-software/apple-macbook": "Apple MacBook",
    "computers-en-software/monitoren": "Monitoren",
    "computers-en-software/tablets": "Tablets",

    # Audio & TV
    "audio-tv-en-foto": "Audio, TV en Foto",
    "audio-tv-en-foto/televisies": "Televisies",
    "audio-tv-en-foto/luidsprekers": "Luidsprekers",
    "audio-tv-en-foto/koptelefoons": "Koptelefoons",

    # Phones
    "telecommunicatie/mobiele-telefoons": "Mobiele Telefoons",
    "telecommunicatie/mobiele-telefoons-apple-iphone": "Apple iPhone",
    "telecommunicatie/mobiele-telefoons-samsung": "Samsung Phones",

    # Gaming
    "spelcomputers-en-games": "Spelcomputers en Games",
    "spelcomputers-en-games/playstation": "PlayStation",
    "spelcomputers-en-games/xbox": "Xbox",
    "spelcomputers-en-games/nintendo": "Nintendo",

    # Home & Garden
    "huis-en-inrichting": "Huis en Inrichting",
    "huis-en-inrichting/meubels": "Meubels",
    "tuin-en-terras": "Tuin en Terras",

    # Vehicles
    "fietsen-en-brommers": "Fietsen en Brommers",
    "fietsen-en-brommers/fietsen-heren": "Heren Fietsen",
    "fietsen-en-brommers/fietsen-dames": "Dames Fietsen",

    # Fashion
    "kleding-dames": "Kleding Dames",
    "kleding-heren": "Kleding Heren",
    "sieraden-tassen-en-uiterlijk": "Sieraden, Tassen en Uiterlijk",
}

# Default categories to scrape if none specified
DEFAULT_CATEGORIES = [
    "computers-en-software/windows-laptops",
    "telecommunicatie/mobiele-telefoons-apple-iphone",
]

# CSS selectors for parsing listing pages
SELECTORS = {
    "listing_container": ".hz-Listing",
    "listing_link": 'a[href*="/v/"]',
    "title": "h3.hz-Listing-title, .hz-Listing-title",
    "price": ".hz-Listing-price",
    "description": ".hz-Listing-description",
    "location": ".hz-Listing-location",
    "date": ".hz-Listing-date",
    "seller_name": ".hz-Listing-seller-name",
    "attributes": ".hz-Attribute",
}

# ScrapingAnt API settings
SCRAPINGANT_CONFIG = {
    "browser": True,
    "proxy_country": "NL",  # Dutch proxy (BE not supported)
    "wait_for_selector": ".hz-Listing",
}

# Output settings
DEFAULT_OUTPUT_DIR = "output"
DEFAULT_CSV_FILENAME = "2dehands_listings.csv"
DEFAULT_JSON_FILENAME = "2dehands_listings.json"
