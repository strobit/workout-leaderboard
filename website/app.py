import sfs_scaper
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
movies = {}
app.config['SECRET_KEY'] = '2c04d03899861c4c5b194881e1ef27c74cf8c0e55741214a'


@app.route("/")
def start():
    # for i, user in enumerate(users):
    #     users[i]['progress'] = random.randint(0, 100)
        # print(f"User: {user['name']}, URL: {user['url']}")
    return render_template('leaderboard.html', users=users)


print("Starting web server...")
users = user_mgr.load_users_from_config(user_mgr.CONFIG_PATH)
for i, user in enumerate(users):
    users[i]['progress'] = random.randint(0, 100)
print(f"Loaded users: {users}")


@app.route("/update_users", methods=['POST'])
def update_users():
    global users
    for i in range(len(users)):
        progress = sfs_scaper.scrape_current_month(users[i]['url'])
        users[i]['progress'] = progress/10
    return redirect(url_for('start'))
