from datetime import datetime, timedelta
import calendar
import requests
import bs4
import json
import math
#import user_mgr

# def scrape_monthly(url, year, month):
#     # Placeholder for scraping logic
#     pass

def _scrape(url):
    try:
        page = requests.get(url, timeout=5)
    except Exception as e:
        print(f"Error retrieving page: {e}")
        return 0
    if page.status_code != 200:
        print(f"Failed to retrieve page: {url}, status code: {page.status_code}")
        return 0
    return page

def scrape_current_month(url):
    # Placeholder for scraping logic
    current_date = datetime.now()
    year = current_date.year
    month = current_date.month
    url = f"{url}/month/month-{year}-{month:02d}.html"
    page = _scrape(url)
    if page == 0:
        return 0
    # print(url)

    # print(page.text)
    soup = bs4.BeautifulSoup(page.content, 'html.parser')
    ret = soup.find(class_="flex items-center gap-x-0.5 pr-2")
    ret = ret.find("div")

    if ret == None:
        return 0

    return int(ret.text)

def timestamp_to_seconds(timestamp):
    try:
        t = timestamp.split(':')
    except:
        return 0
    
    seconds = 0
    for i in range(len(t)):
        seconds += int(t[i]) * math.pow(60, len(t) - i - 1)
    return seconds

# TODO: Instead of this function. Calculate this myself?
def scrape_best_efforts(url):
    
    url = f"{url}/best-efforts.html"
    page = _scrape(url)
    if page == 0:
        return 0

    results = {}
    soup = bs4.BeautifulSoup(page.content, 'html.parser')
    sports = soup.find(id="bestEffortsActivityTypeTabContent")
    if sports == None: # This happens when only one sport is registered
        print(f"Could not find 'bestEffortsActivityTypeTab' for at: {url}")
        #soup.find(id="bestEffortsActivityTypeTabContent")
        return 0
    sports = sports.findChildren("div", recursive=False)
    #sports = sports_soup.findAll('a')
    #sports = [s.attrs['aria-controls'] for s in sports]
    #sports = [s.attrs['bestEffortsRide'] for s in sports]

    for sport_soup in sports:
        sport_name = sport_soup.attrs['id']
        #timeframe_soup = soup.find(id=sport_name)
        timeframes = sport_soup.findAll('a')
        tt = []
        for t in timeframes:
            if 'aria-controls' in t.attrs:
                tt.append(t.attrs['aria-controls'])
        #timeframes = [t.attrs['aria-controls'] for t in timeframes]
        timeframe_result = {}
        for timeframe in tt:
            best_effort_table_soup = soup.find(id=timeframe)
            sub_sport_names = best_effort_table_soup.findAll(class_="px-2 py-3")
            sub_sport_names = [name.text.strip() for name in sub_sport_names]
            subsport_result = {}

            best_effort_soup = best_effort_table_soup.findAll(class_="bg-white border-b")
            for distance_soup in best_effort_soup:
                distance = distance_soup.find(class_="font-medium text-blue-600 hover:underline")
                distance = distance.text.strip().replace(" ", "")

                subsport_result[distance] = {}
                sub_sport_efforts = distance_soup.findAll(class_="px-2 py-2 truncate")
                for i, effort in enumerate(sub_sport_efforts):
                    r = {}
                    r["date"] = effort.text.strip()
                    try:
                        r["time"] = effort.text.strip().split("\n")[0]
                        r["timeSeconds"] = timestamp_to_seconds(r["time"])
                    except:
                        r["time"] = ""
                        r["timeSeconds"] = 0
                    try:
                        r["name"] = effort.text.strip()
                    except:
                        r["name"] = None
                    subsport_result[distance][sub_sport_names[i]] = r
            timeframe_result[timeframe] = subsport_result
        results[sport_name] = timeframe_result
    return results

def scrape_all_activities(url):
    url = f"{url}/fetch-json/activity-data-table.json"
    page = _scrape(url)
    if page == 0:
        return 0
    return page.text

def get_longest_distance(activities, category):
    max = 0
    try:
        for a in activities:
            if a["filterables"]["sportType"] == category:
                dist = a["summables"]["distance"]
                if dist > max:
                    max = dist
    except Exception as e:
        return 0
    return max
           

def extract_values(text):
    stats = {}
    try:
        activities = json.loads(text)
    except:
        activities = 0
        print("Could not load json from text...")
        

    # print(get_longest_distance(activities, "Run"))
    # print(get_longest_distance(activities, "VirtualRide"))
    stats["longestRun"] = get_longest_distance(activities, "Run")
    stats["longestRunMarathonPercentage"] = round(stats["longestRun"] / 42*100, 2)
    return stats
    # for a in activities:
    #     print(a["summables"]["distance"])


# def week_dates():
#     today = datetime.today()
#     start_of_week = today - timedelta(days=today.weekday())  # Monday
#     week_dates = [start_of_week + timedelta(days=i) for i in range(7)]
#     return week_dates

from datetime import datetime, timedelta

from datetime import datetime, timedelta

def current_week_timestamps():
    now = datetime.now()

    start_of_week = now - timedelta(days=now.weekday())
    start_of_week = start_of_week.replace(hour=0, minute=0, second=0, microsecond=0)

    end_of_week = start_of_week + timedelta(days=6, hours=23, minutes=59, seconds=59)

    days_passed = (now - start_of_week).days
    return (int(start_of_week.timestamp()), int(end_of_week.timestamp())), 7, days_passed


def current_month_timestamps():
    now = datetime.now()

    start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    if now.month == 12:
        next_month = now.replace(year=now.year + 1, month=1, day=1)
    else:
        next_month = now.replace(month=now.month + 1, day=1)

    end_of_month = next_month - timedelta(seconds=1)
    days_in_month = calendar.monthrange(now.year, now.month)[1]
    days_passed = (now - start_of_month).days

    return (int(start_of_month.timestamp()), int(end_of_month.timestamp())), days_in_month, days_passed


def current_year_timestamps():
    now = datetime.now()

    # First day of the year
    start_of_year = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)

    # First day of next year
    next_year = now.replace(year=now.year + 1, month=1, day=1)

    # Last moment of current year
    end_of_year = next_year - timedelta(seconds=1)
    days_in_year = 365
    if calendar.isleap(datetime.now().year):
        days_in_year += 1
    days_passed = (now - start_of_year).days

    return (int(start_of_year.timestamp()), int(end_of_year.timestamp())), days_in_year, days_passed

def current_lifetime_timestamps():
    #TODO: change to config
    birth = "02/05-1999"
    now = datetime.now()
    start_date = datetime.strptime(birth, "%d/%m-%Y")
    end_date = start_date.replace(year=2082)
    today = datetime.today().date()
    
    days_passed = (now - start_date).days
    days_in_life = 83 * 365

    return (0, int(end_date.timestamp())), days_in_life, days_passed


# Example usage:
# print("Week:", current_week_timestamps())
# print("Month:", current_month_timestamps())
# print("Year:", current_year_timestamps())




# TEST CASES
# ret = scrape_current_month("https://biking.strobe.nu")
# print(ret)

# text = scrape_all_activities("https://biking.strobe.nu")
# extract_values(text)

# text = scrape_best_efforts("https://biking.strobe.nu", "Run")
# print(text)

# GOALS = user_mgr.load_goals_from_config(user_mgr.CONFIG_PATH)
# text = scrape_best_efforts("https://biking.strobe.nu", "Run", GOALS)
# print(text)

#print(week_dates())

# text = scrape_best_efforts("https://biking.strobe.nu")
# with open("best_efforts.json", "w") as f:
#   f.write(json.dumps(text, indent=4))
# print(text)