import asyncio
import json

import allure
import pytest

from app import get_json

WEATHER_URL = "https://api.open-meteo.com/v1/forecast?latitude=55.75&longitude=37.62&current_weather=true"
DOG_RANDOM_URL = "https://dog.ceo/api/breeds/image/random"
DOG_BREEDS_URL = "https://dog.ceo/api/breeds/list/all"


def attach_json(name, data):
    allure.attach(json.dumps(data, ensure_ascii=False, indent=2), name=name, attachment_type=allure.attachment_type.JSON)


@pytest.mark.asyncio
@allure.feature("JSON response")
@allure.story("Weather API")
@allure.title("Погода в Москве: корректный JSON от Open-Meteo")
@allure.description("Функция get_json возвращает JSON с координатами Москвы и блоком текущей погоды.")
@allure.severity(allure.severity_level.CRITICAL)
@allure.tag("json", "api", "weather")
async def test_get_json_weather(event_loop):
    result = await get_json(WEATHER_URL)
    attach_json("Ответ Open-Meteo", result)

    assert result is not None
    assert result["latitude"] == pytest.approx(55.75, abs=0.1)
    assert result["longitude"] == pytest.approx(37.62, abs=0.1)
    current = result["current_weather"]
    assert {"temperature", "windspeed", "winddirection", "weathercode", "time"} <= set(current)
    assert -60 < current["temperature"] < 50


@pytest.mark.asyncio
@allure.feature("JSON response")
@allure.story("Dog API")
@allure.title("Случайная собака: ссылка на картинку")
@allure.description("get_json возвращает словарь со статусом success и ссылкой на фото.")
@allure.severity(allure.severity_level.NORMAL)
@allure.tag("json", "api", "dogs")
async def test_get_json_random_dog(event_loop):
    result = await get_json(DOG_RANDOM_URL)
    attach_json("Ответ Dog API", result)

    assert result is not None
    assert result["status"] == "success"
    assert result["message"].startswith("https://images.dog.ceo/breeds/")


@pytest.mark.asyncio
@allure.feature("JSON response")
@allure.story("Dog API")
@allure.title("Список пород содержит известные породы")
@allure.description("get_json возвращает словарь всех пород, в нём есть hound с подпородой afghan.")
@allure.severity(allure.severity_level.NORMAL)
@allure.tag("json", "api", "dogs")
async def test_get_json_breeds_list(event_loop):
    result = await get_json(DOG_BREEDS_URL)

    assert result is not None
    assert "afghan" in result["message"]["hound"]


@pytest.mark.asyncio
@allure.feature("Обработка ошибок")
@allure.story("Ответ не 200")
@allure.title("Ошибка сервера ({expected_status}) — функция возвращает None")
@allure.description("Если сервер ответил не 200, get_json не падает, а возвращает None.")
@allure.severity(allure.severity_level.CRITICAL)
@allure.tag("errors")
@pytest.mark.parametrize(
    "url, expected_status",
    [
        ("https://dog.ceo/api/breed/unknownbreed/images", 404),
        ("https://api.open-meteo.com/v1/forecast?latitude=999&longitude=37.62&current_weather=true", 400),
    ],
    ids=["dog-404", "weather-400"],
)
async def test_get_json_returns_none_on_error(event_loop, url, expected_status):
    with allure.step(f"Запрос к {url}, сервер ответит {expected_status}"):
        result = await get_json(url)

    assert result is None


@pytest.mark.asyncio
@allure.feature("JSON response")
@allure.story("Параллельные запросы")
@allure.title("Несколько запросов одновременно через asyncio.gather")
@allure.description("Три запроса к разным API выполняются параллельно, все возвращают данные.")
@allure.severity(allure.severity_level.MINOR)
@allure.tag("async")
async def test_get_json_several_urls_in_parallel(event_loop):
    results = await asyncio.gather(get_json(WEATHER_URL), get_json(DOG_RANDOM_URL), get_json(DOG_BREEDS_URL))

    assert all(result is not None for result in results)
