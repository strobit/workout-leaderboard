import os
import json
import yaml

CONFIG_PATH = "./config/config.yaml"

def load_users_from_config(config_path):
    
    with open(config_path, 'r') as file:
        config = yaml.safe_load(file)
    return config.get('users', [])