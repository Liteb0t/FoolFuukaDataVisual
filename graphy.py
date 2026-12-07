import sqlite3

con = sqlite3.connect("DMP_20261202.sql")
cursor = con.cursor()
# res = cursor.execute("SELECT timestamp FROM Post")
# res.fetchall()
# print(res.fetchall())

# import datetime as dt

import datetime as dt
import numpy as np
times = np.arange(np.datetime64('2021-01-01'),
                  np.datetime64('2026-12-03'), np.timedelta64(1, 'D'))
dmp_ppd_map = {}
g_ppd_map = {}

for time in times:
	dmp_ppd_map[time] = g_ppd_map[time] = 0;

post_dates=[]
for row in cursor.execute("SELECT timestamp FROM Post"):
    date_obj = dt.datetime.fromtimestamp(row[0])
    post_day = np.datetime64(date_obj, 'D')
    # print(post_day)
    if post_day in dmp_ppd_map:
        # print("post_day is in dmp_ppd_map")
        dmp_ppd_map[post_day] += 1
    else:
        print("post_day ", post_day, " is NOT in dmp_ppd_map")

# get /g/ PPD
import json

with open("g.json", "r") as file:
    g_ppd_data = json.load(file)

# print(g_ppd_data)
for g_ppd_row in g_ppd_data:
    date_obj = dt.datetime.fromtimestamp(g_ppd_row["time"] // 1000)
    post_day = np.datetime64(date_obj, 'D')
    print(g_ppd_row)
    if post_day in g_ppd_map:
        # print("post_day is in dmp_ppd_map")
        if g_ppd_row["kind"] == "gap":
            g_ppd_map[post_day] = 0
        else:
            g_ppd_map[post_day] = int(g_ppd_row["g_ppd"])
    else:
        print("post_day ", post_day, " is NOT in g_ppd_map")
        
# Ensure PyQt6 is installed too
# import matplotlib.pyplot as plt
# https://stackoverflow.com/a/37266356/18658154
import matplotlib.pylab as plt
from mpl_toolkits.axisartist.parasite_axes import HostAxes


fig = plt.figure()

host = fig.add_axes((0.13, 0.15, 0.77, 0.73), axes_class=HostAxes)
par1 = host.get_aux_axes(viewlim_mode=None, sharex=host)

host.axis["right"].set_visible(False)

par1.axis["right"].set_visible(True)
par1.axis["right"].major_ticklabels.set_visible(True)
par1.axis["right"].label.set_visible(True)

from matplotlib.dates import (AutoDateFormatter,
                              AutoDateLocator, ConciseDateFormatter, DateFormatter,
                              DayLocator, HourLocator, MicrosecondLocator,
                              MinuteLocator, MonthLocator, RRuleLocator, SecondLocator,
                              WeekdayLocator, YearLocator, rrulewrapper)
# https://matplotlib.org/stable/gallery/ticks/date_formatters_locators.html
locator = MonthLocator(bymonth=[1, 4, 7, 10])
fmt = "%Y-%m"

host.xaxis.set_major_locator(locator)
host.xaxis.set_major_formatter(DateFormatter(fmt))
host.axis["bottom"].major_ticklabels.set(rotation=45, ha="right", visible=True)
# host.tick_params(axis='x', rotation=44, rotation_mode="xtick")
# ax.xaxis.set_major_formatter("%Y-%m")

host.grid(visible=True, axis='x')

g_ppd_lists = sorted(g_ppd_map.items()) # sorted by key, return a list of tuples
x, y = zip(*g_ppd_lists)
ph = host.plot(x, y, label="/g/ posts per day")

dmp_ppd_lists = sorted(dmp_ppd_map.items()) # sorted by key, return a list of tuples
x, y = zip(*dmp_ppd_lists) # unpack a list of pairs into two tuples
p1 = par1.plot(x, y, label="/dmp/ posts per day")

host.set(ylim=(0, 30000), ylabel="/g/ posts per day")
par1.set(ylim=(0, 500), ylabel="/dmp/ posts per day")

host.legend()

plt.show()

# x = np.linspace(0, 2 * np.pi, 200)
# y = np.sin(x)

# fig, ax = plt.subplots()
# ax.plot(x, y)
# plt.show()
