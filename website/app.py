
from website import sfs_scraper, user_mgr
import random
import os
import json
import http
import threading
import time
from datetime import datetime, timedelta

from flask import Flask, url_for, render_template, request, redirect, Response
import http.server

import sys

app = Flask(__name__, static_folder='static')
app.config['SECRET_KEY'] = '2c04d03899861c4c5b194881e1ef27c74cf8c0e55741214a'

@app.errorhandler(404)
# inbuilt function which takes error as parameter
def not_found(e):
# defining function
  return render_template("error/404.html")

@app.errorhandler(500)
def internal_server_error(e):
    print(e)
    return render_template("error/500.html")

# @app.route('/static/<path:name>')
# def send_static_files(name):
#     return send_from_directory(name, path)


@app.route("/")
def start():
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

@app.route("/user/<username>")
def user_page(username):
    user = user_mgr.get_user_from_name(USERS, username)
    timeframes = ["weekly", "monthly", "yearly", "lifetime"]
    if user is None:
        return render_template('error/404.html'), 404
    return render_template('/user.html', user=user, timeframes=timeframes)

# This function should display each users individual goals, and if they have completed them
@app.route("/user/<username>/goals")
def goals_user(username):
    user = user_mgr.get_user_from_name(USERS, username)
    if user is None:
        return render_template('error/404.html'), 404
    if user.goals is None:
        return render_template('error/404.html'), 404
    return render_template('/goals/goals_user.html', user=user)

@app.route("/goals")
def goals():
    # TODO: Sanitize distance
    
    timeframes = ["weekly", "monthly", "yearly", "lifetime"]
    users=[]
    for u in USERS:
        if not u.goals is None:
            users.append(u)
    return render_template('goals/goals.html', users=users, timeframes=timeframes)

@app.route("/goals/<timeframe>")
def goals_timeframe(timeframe):
    # TODO: Sanitize distance
    user = user_mgr.get_user_from_name(USERS, username)
    if user is None:
        return render_template('error/404.html'), 404
    return render_template('goals/goals_timeframe.html', user=user)

@app.route("/<username>/goals/<timeframe>")
def goals_user_timeframe(username, timeframe):
    # TODO: Sanitize distance
    user = user_mgr.get_user_from_name(USERS, username)
    if user is None or user.goals is None:
        return render_template('error/404.html'), 404
    
    goal_list = []
    for g in user.goals:
        if g.timeframe == timeframe:
            goal_list.append(g)
    
    return render_template('/goals/goals_user_timeframe.html', user=user, goals=goal_list, timeframe=timeframe)

@app.route("/<username>/goals/<timeframe>/details")
def goals_user_timeframe_details(username, timeframe):
    # TODO: Sanitize distance
    user = user_mgr.get_user_from_name(USERS, username)
    if user is None or user.goals is None:
        return render_template('error/404.html'), 404
    
    goal_list = []
    for g in user.goals:
        if g.timeframe == timeframe:
            goal_list.append(g)
    
    return render_template('/goals/goals_user_timeframe_details.html', user=user, goals=goal_list, timeframe=timeframe)


#TODO: Decide if this function is needed
@app.route("/<username>/goal/<int:i>")
def goal(username, i):
    #TODO: Sanitize distance
    user = user_mgr.get_user_from_name(USERS, username)
    if user == None:
        return render_template('error/404.html'), 404
    #for goal in user.goals:
        
    return render_template('goals/goal.html', user=user)

@app.route("/admin")
def admin():
    if app.debug == True:
        return render_template('admin.html')
    else:
        return ('', 204)

@app.route("/update_users", methods=['POST'])
def update_users():
    if app.debug == False:
        return ('', 204)
    for u in USERS:
        #activities = sfs_scraper.scrape_all_activities(self, user)
        #progress = sfs_scaper.scrape_current_month(users[i]['url'])
        #users[i]['progress'] = progress/10
        u.update_user(GOALS)
    return redirect(url_for('start'))

@app.route("/save_users", methods=['POST'])
def save_users():
    if app.debug == False:
        return ('', 204)
    user_mgr.save_users_to_cache(USERS, "cache/cache.json")
    return redirect(url_for('start'))
    
@app.route("/load_users", methods=['POST'])
def load_users():
    if app.debug == False:
        return ('', 204)
    return redirect(url_for('start'))

def update_at_top_of_hour():
    def loop():
        while True:
            now = datetime.now()

            # Compute next top-of-hour
            next_hour = (now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1, minutes=1))

            # Sleep until next hour
            sleep_seconds = (next_hour - now).total_seconds()
            print("Next update in: " + str(sleep_seconds))
            time.sleep(sleep_seconds)

            # Run the task
            print("Triggering automatic update...")
            for u in USERS:
                u.update_user(GOALS)
            print("Finished automatic update.")
    
    print("Starting thread triggering an update each hour.")
    t = threading.Thread(target=loop, daemon=True)
    t.start()
    return t



# STARTUP
# 1. Load config
# 2. Load cache
# 2.1 Check latest update time
# 2.2 If older then 1h update
# 3. Update each hour
# 3.1 Save to cache?

# TODO: Read config for update time frequency instead fixed of 1h

print("Starting web server...")
GOALS = user_mgr.load_goals_from_config(user_mgr.CONFIG_PATH)
if app.debug == True:
    print("Try to load users from cache...")
    ret = user_mgr.load_users_from_cache("cache/cache.json")
    if ret == 0:
        print("No cache found, downloading data..")
        USERS = user_mgr.load_users_from_config(user_mgr.CONFIG_PATH)
        for u in USERS:
            u.update_user(GOALS)
    else:
        #USERS = user_mgr.load_users_from_config(user_mgr.CONFIG_PATH)
        # if len(USERS) != len(ret):
        #     print("Cache not up to date, updating anyway")
        #     for i in range(len(USERS)):
        #         USERS[i].update_user(GOALS)
        # else:
        print("Successfully loaded data from cache")
        USERS = ret
else:
    print("Loading config and downloading data..")
    USERS = user_mgr.load_users_from_config(user_mgr.CONFIG_PATH)
    for u in USERS:
        u.update_user(GOALS)

#user_mgr.save_users_to_cache(USERS, "cache/user.json")
#print(USERS)

#print(f"Loaded users: {user}")
print("Loaded users: " + str([u.name for u in USERS]))

update_at_top_of_hour()

#sfs_scaper.extract_values(users[i]["url"])