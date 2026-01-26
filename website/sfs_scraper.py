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
    # print(ret)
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

def scrape_best_efforts(url, sport, goals=None):
    
    url = f"{url}/best-efforts.html"
    page = _scrape(url)
    if page == 0:
        return 0
    
    soup = bs4.BeautifulSoup(page.content, 'html.parser')
    #print(soup)
    #with open('out.txt', 'w') as output:
    #    output.write(str(soup))
    results = soup.find(id=f"bestEfforts{sport}")
    if results == None:
        print(f"Could not find bestEfforts{sport}")
        return 0
    
    best_efforts = {}
    results = results.findAll(class_="bg-white border-b")
    for res in results:
        distance = res.find(class_="font-medium text-blue-600 hover:underline")
        distance = distance.text.strip().replace(" ", "")
        
        metrics = res.findAll(class_="px-2 py-2 truncate")
        # for m in metrics:
        #     print(m.text)
        # print("Dist :", distance)
        # print("Date:", metrics[0].text.strip())
        # print("Time:", metrics[1].text.split()[0].strip())
        # print("Name:", metrics[2].text.strip())
        best_efforts[distance] = {}
        best_efforts[distance]["date"] = metrics[0].text.strip()
        try:
            best_efforts[distance]["time"] = metrics[1].text.strip().split("\n")[0]
            best_efforts[distance]["timeSeconds"] = timestamp_to_seconds(best_efforts[distance]["time"])
        except:
            best_efforts[distance]["time"] = ""
            best_efforts[distance]["timeSeconds"] = 0
        if goals != None:
            if distance in goals["time"]:
                best_efforts[distance]["timeGoal"] = goals["time"][distance]
                if best_efforts[distance]["timeSeconds"] != 0:
                    best_efforts[distance]["timeGoalPercentage"] = round(goals["time"][distance]*100/best_efforts[distance]["timeSeconds"], 2)
        best_efforts[distance]["name"] = metrics[2].text.strip()
        
    #print(best_efforts)
    return best_efforts
            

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
    if text != 0:
        activities = json.loads(text)
    else:
        activities = 0
        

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