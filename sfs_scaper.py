from datetime import datetime
import requests
import bs4
import json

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

def scrape_best_efforts(url, sport):
    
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
    
    best_effors = {}
    results = results.findAll(class_="bg-white border-b")
    for distance in results:
        len = distance.find(class_="font-medium text-blue-600 hover:underline")
        len = len.text.strip().replace(" ", "")
        
        metrics = distance.findAll(class_="px-2 py-2 truncate")
        # for m in metrics:
        #     print(m.text)
        # print("Len :", len)
        # print("Date:", metrics[0].text.strip())
        # print("Time:", metrics[1].text.split()[0].strip())
        # print("Name:", metrics[2].text.strip())
        best_effors[len] = {}
        best_effors[len]["date"] = metrics[0].text.strip()
        best_effors[len]["time"] = metrics[1].text.split("\n")[0].strip()
        best_effors[len]["name"] = metrics[2].text.strip()
        
    #print(best_effors)
    return best_effors
            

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

#text = scrape_best_efforts("https://biking.strobe.nu", "Run")
#print(text)