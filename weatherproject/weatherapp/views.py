import datetime
import logging
import random
import requests
from django.conf import settings
from django.contrib import messages
from django.shortcuts import render

logger = logging.getLogger(__name__)

OPENWEATHER_API_KEY = settings.OPENWEATHER_API_KEY
UNSPLASH_ACCESS_KEY = settings.UNSPLASH_ACCESS_KEY
DEFAULT_BACKGROUND = (
    "https://images.pexels.com/photos/3008509/"
    "pexels-photo-3008509.jpeg?auto=compress&cs=tinysrgb&w=1600"
)


def home(request):
    city = (
        request.POST.get("city", "Pune").strip()
        if request.method == "POST"
        else "Pune"
    )

    if not city:
        city = "Pune"

    try:
        weather_response = requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={
                "q": city,
                "appid": OPENWEATHER_API_KEY,
                "units": "metric",
            },
            timeout=10,
        )
        weather_response.raise_for_status()
        weather_data = weather_response.json()

        image_url, photographer_name, photographer_url = get_city_image(city)

        context = {
            "description": weather_data["weather"][0]["description"].title(),
            "icon": weather_data["weather"][0]["icon"],
            "temp": round(weather_data["main"]["temp"]),
            "day": datetime.date.today(),
            "city": weather_data["name"],
            "exception_occurred": False,
            "image_url": image_url or DEFAULT_BACKGROUND,
            "image_credit_name": photographer_name,
            "image_credit_url": photographer_url,
        }

    except (requests.RequestException, KeyError, ValueError) as error:
        logger.warning("Weather request failed for city '%s': %s", city, error)
        messages.error(
            request,
            "City not found or weather data is temporarily unavailable.",
        )

        context = {
            "description": "Clear Sky",
            "icon": "01d",
            "temp": 25,
            "day": datetime.date.today(),
            "city": "Indore",
            "exception_occurred": True,
            "image_url": DEFAULT_BACKGROUND,
            "image_credit_name": "",
            "image_credit_url": "",
        }

    return render(request, "weatherapp/index.html", context)


def get_city_image(city):
    """Return a landscape Unsplash image and photographer attribution."""
    if not UNSPLASH_ACCESS_KEY:
        logger.warning("Unsplash access key is missing.")
        return "", "", ""

    try:
        response = requests.get(
            "https://api.unsplash.com/search/photos",
            headers={
                "Authorization": f"Client-ID {UNSPLASH_ACCESS_KEY}",
                "Accept-Version": "v1",
            },
            params={
                "query": f"{city} city skyline",
                "per_page": 10,
                "orientation": "landscape",
                "content_filter": "high",
            },
            timeout=10,
        )
        response.raise_for_status()

        results = response.json().get("results", [])
        if not results:
            return "", "", ""

        photo = random.choice(results)
        image_url = photo["urls"]["regular"]
        photographer_name = photo["user"]["name"]
        photographer_url = photo["user"]["links"]["html"]

        return image_url, photographer_name, photographer_url

    except (requests.RequestException, KeyError, ValueError) as error:
        logger.warning("Could not load Unsplash image for '%s': %s", city, error)
        return "", "", ""