
import random
import os
import json
import http

from flask import Flask, url_for, render_template, request, redirect, Response
import user_mgr
import http.server

import sys
sys.path.append('../')

app = Flask(__name__)
app.run(use_reloader=False)
movies = {}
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

@app.route('/static/<path:name>')
def send_static_files(name):
    return send_from_directory(name, path)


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
    if user is None:
        return render_template('error/404.html'), 404
    return render_template('/user.html', user=user)

# This function should display each users individual goals, and if they have completed them
@app.route("/user/<username>/goals")
def goals_user(username):
    # TODO: Sanitize distance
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

#TODO: Decide if this function is needed
@app.route("/<username>/goal/<int:i>")
def goal(username, i):
    #TODO: Sanitize distance
    user = user_mgr.get_user_from_name(USERS, username)
    if user == None:
        return render_template('error/404.html'), 404
    #for goal in user.goals:
        
    return render_template('goals/goal.html', user=user)

@app.route("/update_users", methods=['POST'])
def update_users():
    for u in USERS:
        #activities = sfs_scraper.scrape_all_activities(self, user)
        #progress = sfs_scaper.scrape_current_month(users[i]['url'])
        #users[i]['progress'] = progress/10
        u.update_user(GOALS)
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
    for u in USERS:
        u.update_user(GOALS)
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
#print(USERS)

#print(f"Loaded users: {user}")
#sfs_scaper.extract_values(users[i]["url"])