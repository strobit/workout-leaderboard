import sfs_scraper
import user_mgr
import http.server
from flask import Flask, url_for, render_template, request, flash, redirect, Response
import random
import os
import json
import http

import sys
sys.path.append('../')

app = Flask(__name__)
app.run(use_reloader=False)
movies = {}
app.config['SECRET_KEY'] = '2c04d03899861c4c5b194881e1ef27c74cf8c0e55741214a'

@app.route('/static/<path:name>')
def send_static_files(name):
    return send_from_directory(name, path)

@app.route("/")
def start():
    # for i, user in enumerate(users):
    #     users[i]['progress'] = random.randint(0, 100)
        # print(f"User: {user['name']}, URL: {user['url']}")
    
    # Validate users before rendering:
    # TODO: Move this to when importing config instead.
    u = []
    for user in USERS:
        # if user["best_efforts"] != 0:
            u.append(user)
    
    return render_template('leaderboard.html', users=u)

@app.route("/fastest/<distance>")
def fastest(distance):
    #TODO: Sanitize distance
    u = []
    for user in USERS:
        if user.best_efforts != 0:
            if distance in user.best_efforts:
                u.append(user)

    return render_template('fastest.html', users=u, distance=distance)


# This function should display each users individual goals, and if they have completed them
# @app.route("/goals")
# def goals():

                

@app.route("/update_users", methods=['POST'])
def update_users():
    global USERS
    for i in range(len(USERS)):
        #progress = sfs_scaper.scrape_current_month(users[i]['url'])
        #users[i]['progress'] = progress/10
        USERS[i].update_user(GOALS)
    return redirect(url_for('start'))

@app.route("/save_users", methods=['POST'])
def save_users():
    user_mgr.save_users_to_cache(USERS, "cache/cache.json")
    return redirect(url_for('start'))
    
@app.route("/load_users", methods=['POST'])
def load_users():
    return redirect(url_for('start'))




# STARTUP

print("Starting web server...")
GOALS = user_mgr.load_goals_from_config(user_mgr.CONFIG_PATH)
print("Try to load users from file...")
ret = user_mgr.load_users_from_cache("cache/cache.json")
if ret == 0:
    print("No cache found, downloading data..")
    USERS = user_mgr.load_users_from_config(user_mgr.CONFIG_PATH)
    for i in range(len(USERS)):
        USERS[i].update_user(GOALS)
        #progress = sfs_scaper.scrape_current_month(users[i]['url'])
        #users[i]['progress'] = progress/10
else:
    #USERS = user_mgr.load_users_from_config(user_mgr.CONFIG_PATH)
    # if len(USERS) != len(ret):
    #     print("Cache not up to date, updating anyway")
    #     for i in range(len(USERS)):
    #         USERS[i].update_user(GOALS)
    # else:
    print("Successfully loaded data from cache")
    USERS = ret

#user_mgr.save_users_to_cache(USERS, "cache/user.json")
print(USERS)


#print(f"Loaded users: {user}")
#sfs_scaper.extract_values(users[i]["url"])