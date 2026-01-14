import os
import json
import yaml
import sfs_scraper

CONFIG_PATH = "./config/config.yaml"

def load_users_from_config(config_path):
    
    with open(config_path, 'r') as file:
        config = yaml.safe_load(file)
    return config.get('users', [])

def load_goals_from_config(config_path):
    
    with open(config_path, 'r') as file:
        config = yaml.safe_load(file)
    return config.get('goals', [])

def update_user(user, goals):
    
    user["progress"] = sfs_scraper.scrape_current_month(user["url"])
    user["best_efforts"] = sfs_scraper.scrape_best_efforts(user["url"], "Run", goals)
    activities = sfs_scraper.scrape_all_activities(user["url"])
    user["stats"] = sfs_scraper.extract_values(activities)
        
    return user
    
def save_users_to_cache(data, path):
    with open(path, 'w') as file:
        json.dump(data, file, indent=4)
    return

def load_users_from_cache(path):
    try:
        with open(path, 'r') as file:
            data = "".join(file.readlines())
        data = json.loads(data)
    except Exception as e:
        return 0
    return data
        