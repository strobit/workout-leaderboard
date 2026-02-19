import os
import json
import yaml
import jsonpickle
from datetime import datetime, timedelta
from website import sfs_scraper

CONFIG_PATH = "./config/config.yaml"

def load_users_from_config(config_path):
    
    with open(config_path, 'r') as file:
        config = yaml.safe_load(file)
    users = []
    data = config.get('users', [])
    for u in data:
        users.append(User(u))
    return users

def load_goals_from_config(config_path):
    
    with open(config_path, 'r') as file:
        config = yaml.safe_load(file)
    return config.get('goals', [])

def save_users_to_cache(data, path):
    with open(path, 'w') as file:
        json_string = jsonpickle.encode(data)
        file.write(json_string)
        #json.dump(json_string, file, indent=4)
    return

def load_users_from_cache(path):
    #recreated_obj = jsonpickle.decode(json_string)
    try:
        with open(path, 'r') as file:
            data = file.readline()
        recreated_obj = jsonpickle.decode(data)
    except Exception as e:
        return 0
    return recreated_obj


class Goal:
    def __init__(self, timeframe, data):
        self.timeframe = timeframe
        self.label = data["label"]
        self.type = data["type"]
        self.unit = data["unit"]
        self.goal = data["goal"]
        self.sportTypesToInclude = data["sportTypesToInclude"]
        self.progress = 0
        self.progressPercentage = 0
        
    def is_activity_part_of_goal(self, activity, interval):
        if not activity["filterables"]["sportType"] in self.sportTypesToInclude:
            return False
        
        #TODO: Should I really need to divide by 1000 here?
        activity_time = int(activity["filterables"]["start-date"]/1000)
        if activity_time < interval[0] or activity_time > interval[1]:
            return False

        return True
        
    def calculate_progress(self, activities):
        if activities == None:
            return
        a_part = []
        if self.timeframe == "weekly":
            interval, self.daysTotal, self.daysPassed = sfs_scraper.current_week_timestamps()
        elif self.timeframe == "monthly":
            interval, self.daysTotal, self.daysPassed = sfs_scraper.current_month_timestamps()
        elif self.timeframe == "yearly":
            interval, self.daysTotal, self.daysPassed = sfs_scraper.current_year_timestamps()
        elif self.timeframe == "lifetime":
            interval, self.daysTotal, self.daysPassed = sfs_scraper.current_lifetime_timestamps()
        else:
            print(f"Timeframe not implemented: {self.timeframe}")
            return
            
        #print(activities)
        for a in activities:
            if self.is_activity_part_of_goal(a, interval):
                a_part.append(a)
        
        if self.type == 'distance':
            filter = "distance"
        elif self.type == 'movingTime':
            filter = "moving-time"
        elif self.type == 'elevation':
            filter = "elevation"
        elif self.type == 'calories':
            filter = "calories"
        else:
            print(f"Goal not implemented: {self.type}")
            return
        
        self.progress = 0
        for a in a_part:
            self.progress += a["summables"][filter]
        self.progress = round(self.progress)
        self.progressPercentage = round(self.progress / self.goal * 100)

        self.daysPassed += 1 # The current day should be counted as passed.
        self.onTrackDailyAverage = round(self.goal/self.daysTotal, 2)
        self.onTrackValue = self.daysPassed/self.daysTotal * self.goal
        self.onTrackStatus = self.progress >= self.onTrackValue
        self.onTrackDiff = round(self.progress - self.onTrackValue, 2)


class User:
    def __init__(self, data):
        # TODO: Add checks here 
        self.name = data["name"]
        self.url = data["url"]
        
        if "goals" in data:
            self.goals = []
            for time in data["goals"]:
                for entry in data["goals"][time]:
                    self.goals.append(Goal(timeframe=time, data=entry))
        else:
            self.goals = None

    def update_user(self, global_goals):
        self.data = {}
        self.data["progress"] = sfs_scraper.scrape_current_month(self.url)
        #self.data["best_efforts"] = sfs_scraper.scrape_best_efforts(self.url, "Run", global_goals)
        self.data["best_efforts"] = sfs_scraper.scrape_best_efforts(self.url)
        text = sfs_scraper.scrape_all_activities(self.url)
        self.data["stats"] = sfs_scraper.extract_values(text)
        try:
            self.data["activities"] = json.loads(text)
        except:
            self.data["activities"] = None
            print(f"User {self.name}: Could not load activities from json..." )
        
        if self.goals != None:
            for g in self.goals:
                g.calculate_progress(self.data["activities"])

    def toJSON(self):
        return json.dumps(
            self,
            default=lambda o: o.__dict__, 
            sort_keys=True,
            indent=4)

                    
def get_user_from_name(users, username):
    for u in users:
        if u.name == username:
            return u
    return None
