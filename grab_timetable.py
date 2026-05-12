from typing import Any, Literal, TypeVar
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import requests
import json

T = TypeVar("T")


def poll_json_endpoint(driver: webdriver.Chrome, endpoint: str) -> Any:
    """Makes a web request with the same cookies as the driver."""
    print("Polling", endpoint)
    cookies_list: list[dict[str, str]] = driver.get_cookies()  # type: ignore
    cookies: dict[str, str] = {}
    for cookie in cookies_list:
        #print("Setting cookie: ", cookie["name"], "=", cookie["value"])
        cookies[cookie["name"]] = cookie["value"]
    return requests.get(endpoint, cookies=cookies).json()


def get_classes(driver: webdriver.Chrome, term: str, subjects: list[str]) -> Any:
    """Get classes for the specified term and subjects. This takes some time, as
    the driver must navigate through the menus manually."""
    # Have to navigate manually otherwise it doesn't recognize which classes you want to see
    # Apparently this isn't required for the subject list though? Weird endpoint design tbh
    # I assume there's some cookie that I can set but I can't see where it's happening
    navigate_to_search(driver, term, subjects)

    # https://apps.ban.ufv.ca/StudentRegistrationSsb/ssb/searchResults/searchResults?txt_subject=ADED%2CANTH%2CAH&txt_term=202605&startDatepicker=&endDatepicker=&uniqueSessionId=ic8ba1778008941776&pageOffset=0&pageMaxSize=10&sortColumn=subjectDescription&sortDirection=asc
    return poll_json_endpoint(driver, f"https://apps.ban.ufv.ca/StudentRegistrationSsb/ssb/searchResults/searchResults?txt_subject={'%2C'.join(subjects)}&txt_term={term}&pageMaxSize=1000")


def get_subjects(driver: webdriver.Chrome, term: str) -> list[dict[Literal["code", "description"], str]]:
    """Get all available subjects for a term."""
    return poll_json_endpoint(driver, f"https://apps.ban.ufv.ca/StudentRegistrationSsb/ssb/classSearch/get_subject?searchTerm=&term={term}&offset=1&max=1000")


def navigate_to_search(driver: webdriver.Chrome, term: str, subjects: list[str]):
    """Navigate the driver through the Browse Classes search menus for """
    # Load initial page
    driver.get(
        "https://apps.ban.ufv.ca/StudentRegistrationSsb/ssb/term/termSelection?mode=search")

    # Select term
    # Been trying to get rid of this too but I don't know what endpoint it's hitting
    driver.find_element(By.CLASS_NAME, "select2-arrow").find_element(
        By.CSS_SELECTOR, '[role="presentation"]').click()
    driver.find_element(By.ID, "s2id_autogen1_search").send_keys(term)
    driver.find_element(By.ID, term).click()
    driver.find_element(By.ID, "term-go").click()

    # Turns out we don't need to select all of the subjects if we hit the resetDataForm endpoint first
    # This is very convenient
    poll_json_endpoint(
        driver, "https://apps.ban.ufv.ca/StudentRegistrationSsb/ssb/classSearch/resetDataForm")

    # # Select all subjects
    # driver.find_element(By.CLASS_NAME, "select2-choices").click()
    # for subject in subjects:
    #     driver.find_element(By.CLASS_NAME, "select2-input").send_keys(subject)
    #     driver.find_element(By.ID, subject).click()

    # driver.find_element(By.ID, "search-go").click()


def get_term(driver: webdriver.Chrome, term: str) -> list[Any]:
    subjects = [s["code"] for s in get_subjects(driver, term)]
    res = get_classes(driver, term, subjects)
    return res["data"]

def get_terms(driver: webdriver.Chrome) -> list[dict[Literal["code", "description"], str]]:
    return poll_json_endpoint(driver, "https://apps.ban.ufv.ca/StudentRegistrationSsb/ssb/classSearch/getTerms?searchTerm=&offset=1&max=1000")

# Semester tags (starting months)
# Fall: 09
# Summer: 05
# Winter: 01
# Trades: 07
# Cont. Ed: 04 (Summer), 00 (Winter), 08 (Fall)
term = "202605"

# Set up selenium (headless, waits for interactions to resolve)
options = Options()
options.add_argument("--headless")
driver = webdriver.Chrome(options)
driver.implicitly_wait(5)
driver.set_page_load_timeout(10)

terms = {}
for term_info in get_terms(driver):
    terms[term_info["code"]] = term_info["description"]
    # Get classes from a given term
    print(f"Scraping term '{term_info["description"]}'")
    classes = get_term(driver, term_info["code"])
    # Save classes to output file
    print(len(classes), "classes scraped")

    with open(f"public/classes-{term_info["code"]}.json", "w") as file:
        json.dump({"description": term_info["description"], "classes": classes}, file)

with open(f"public/terms.json", "w") as file:
        json.dump(terms, file)