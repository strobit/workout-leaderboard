import os
import json
import yaml
import sfs_scraper
import jsonpickle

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
        print("GOAL:")
        print(data)
        
        self.label = data["label"]
        self.type = data["type"]
        self.unit = data["unit"]
        self.goal = data["goal"]
        self.sportTypesToInclude = data["sportTypesToInclude"]
        
    def calculate_progress(self):
        scrape_current_month(self,user)
        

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
        
    def update_user(self, goals):
        self.data = {}
        self.data["progress"] = sfs_scraper.scrape_current_month(self.url)
        self.data["best_efforts"] = sfs_scraper.scrape_best_efforts(self.url, "Run", goals)
        self.data["activities"] = sfs_scraper.scrape_all_activities(self.url)
        self.data["stats"] = sfs_scraper.extract_values(self.data["activities"])
        
    def toJSON(self):
        return json.dumps(
            self,
            default=lambda o: o.__dict__, 
            sort_keys=True,
            indent=4)
            
        
# def calculate_goal_progress(users):
#     for u in users:
#         p = []
#         if "goals" in u:
#             if "monthly" in u["goals"]:
#                 if "distance" in u["goals"]
#                     run =
                    