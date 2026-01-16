from datetime import datetime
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
        page = requests.get(url)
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

def get_longest_distance(activites, category):
    max = 0
    try:
        for a in activites:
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




# ret = scrape_current_month("https://biking.strobe.nu")
# print(ret)

# text = scrape_all_activities("https://biking.strobe.nu")
# extract_values(text)

# text = scrape_best_efforts("https://biking.strobe.nu", "Run")
# print(text)

# GOALS = user_mgr.load_goals_from_config(user_mgr.CONFIG_PATH)
# text = scrape_best_efforts("https://biking.strobe.nu", "Run", GOALS)
# print(text)