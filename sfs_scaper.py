from datetime import datetime
import requests
import bs4

# def scrape_monthly(url, year, month):
#     # Placeholder for scraping logic
#     pass

def scrape_current_month(url):
    # Placeholder for scraping logic
    current_date = datetime.now()
    year = current_date.year
    month = current_date.month
    url = f"{url}/month/month-{year}-{month:02d}.html"

    # print(url)
    try:
        page = requests.get(url)
    except Exception as e:
        print(f"Error retrieving page: {e}")
        return 0
    if page.status_code != 200:
        print(f"Failed to retrieve page: {url}, status code: {page.status_code}")
        return 0
    # print(page.text)
    soup = bs4.BeautifulSoup(page.content, 'html.parser')
    ret = soup.find(class_="flex items-center gap-x-0.5 pr-2")
    ret = ret.find("div")
    # print(ret)
    return int(ret.text)


# ret = scrape_current_month("https://biking.strobe.nu")
# print(ret)
