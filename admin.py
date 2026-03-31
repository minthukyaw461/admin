#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Ruijie Turbo Bypass - Admin Dashboard (No Internal Boxes)

import requests
import os
import time
import sys
import json
from datetime import datetime, timedelta

# ---------- Firebase Configuration ----------
FIREBASE_URL = "https://minthukyaw-4f239-default-rtdb.firebaseio.com"
BASE_URL = f"{FIREBASE_URL}/whitelist"
KILL_LIST_URL = f"{FIREBASE_URL}/kill_list"
CONTACT_URL = f"{FIREBASE_URL}/contact.json"
NOTICE_URL = f"{FIREBASE_URL}/notice.json"
INDIVIDUAL_MSG_URL = f"{FIREBASE_URL}/user_messages"

# ---------- UI Constants ----------
G, R, Y, C, W, B, P, RS = "\033[1;32m", "\033[1;31m", "\033[1;33m", "\033[1;36m", "\033[1;37m", "\033[1;34m", "\033[1;35m", "\033[0m"

def clear():
    os.system('clear' if os.name == 'posix' else 'cls')

def draw_header(title, color):
    """Only the main header uses the original box style."""
    clear()
    width = 50
    print(f"{color}╔{'═' * (width-2)}╗{RS}")
    print(f"{color}║ {RS}{W}{title.center(width-4)}{RS} {color}║{RS}")
    print(f"{color}╚{'═' * (width-2)}╝{RS}")

def parse_duration(duration_str):
    now = datetime.now()
    try:
        unit = duration_str[-1].lower()
        amount = int(duration_str[:-1])
        if unit == 'm':
            return (now + timedelta(minutes=amount)).strftime("%Y-%m-%d %H:%M")
        if unit == 'h':
            return (now + timedelta(hours=amount)).strftime("%Y-%m-%d %H:%M")
        if unit == 'd':
            return (now + timedelta(days=amount)).strftime("%Y-%m-%d %H:%M")
        return duration_str
    except:
        return "error"

def get_expiry_status(expiry_str):
    """Return a formatted expiry string with color."""
    if expiry_str == "unlimited":
        return f"{G}LIFETIME{RS}"
    try:
        exp_date = datetime.strptime(expiry_str, "%Y-%m-%d %H:%M")
        days_left = (exp_date - datetime.now()).days
        hours_left = int((exp_date - datetime.now()).seconds / 3600)
        if days_left < 0:
            return f"{R}EXPIRED{RS}"
        elif days_left == 0 and hours_left > 0:
            return f"{R}{hours_left}h left{RS}"
        elif days_left <= 3:
            return f"{R}{days_left}d left{RS}"
        else:
            return f"{Y}{expiry_str}{RS}"
    except:
        return f"{Y}{expiry_str}{RS}"

# ==================== 1. ADD USER ====================
def add_new_user_smart():
    draw_header("ADD NEW USER", G)
    uid = input(f"\n {W}❯ Device ID   : {RS}").upper().strip()
    name = input(f" {W}❯ User Name   : {RS}").strip()

    if uid and name:
        while True:
            print(f"\n {B}❯ Plan: [1] Unlimited [2] Time [0] Cancel{RS}")
            p = input(f" {C}❯ Choice: {RS}").strip()
            if p == '1':
                exp = "unlimited"
                break
            if p == '2':
                dur = input(f" {Y}❯ Duration (1h, 1d, 1m): {RS}").lower()
                exp = parse_duration(dur)
                if exp != "error":
                    break
            if p == '0':
                return

        user_data = {"name": name, "expiry": exp}
        response = requests.put(f"{BASE_URL}/{uid}.json", json=user_data)

        if response.status_code == 200:
            requests.delete(f"{KILL_LIST_URL}/{uid}.json")
            requests.delete(f"{KILL_LIST_URL}/{uid}_name.json")

            if exp == "unlimited":
                print(f"\n {G}[✔] {name} Registered as UNLIMITED user!{RS}")
            else:
                print(f"\n {G}[✔] {name} Registered! Expires: {exp}{RS}")
        else:
            print(f"\n {R}[✘] Registration Failed!{RS}")

        input(f"\n {Y}❯ Press [ENTER] to return to main menu...{RS}")
    else:
        print(f"\n {R}[!] Device ID and User Name cannot be empty!{RS}")
        time.sleep(1.5)

# ==================== 2. UPDATE USER PLAN ====================
def update_user_plan():
    while True:
        draw_header("UPDATE USER PLAN", Y)

        try:
            response = requests.get(f"{BASE_URL}.json")
            if response.status_code != 200:
                print(f" {R}[!] Cannot connect to database!{RS}")
                time.sleep(1.5)
                return
            data = response.json()
            if not data:
                print(f" {R}[!] Database Empty!{RS}")
                time.sleep(1.5)
                return
        except:
            print(f" {R}[!] Connection Error!{RS}")
            time.sleep(1.5)
            return

        users = []
        for uid, val in data.items():
            if isinstance(val, dict):
                name = val.get('name', 'Unknown')
                expiry = val.get('expiry', 'unlimited')
            else:
                name = str(val)
                expiry = 'unlimited'
            users.append((uid, name, expiry))

        users.sort(key=lambda x: (x[2] == "unlimited", x[1]))

        print(f"\n {W}──────────────────────────────────────────────────────────{RS}")
        print(f" {W}  Available users:{RS}")
        print(f" {W}──────────────────────────────────────────────────────────{RS}")
        for idx, (uid, name, expiry) in enumerate(users, 1):
            if expiry == "unlimited":
                type_tag = f"{G}UNLIMITED{RS}"
                expiry_info = ""
            else:
                type_tag = f"{C}TIME{RS}"
                expiry_info = f" | {get_expiry_status(expiry)}"
            print(f"  {W}[{idx:02}]{RS} {G}{name:<20}{RS} {type_tag} {expiry_info} | ID: {uid[:10]}...")
        print(f" {W}──────────────────────────────────────────────────────────{RS}")

        sel = input(f"\n {Y}❯ Select User No to Update (or 0 to cancel): {RS}").strip()
        if sel == '0':
            break

        if sel.isdigit() and 1 <= int(sel) <= len(users):
            target_id, target_name, target_exp = users[int(sel)-1]
            if target_exp == "unlimited":
                print(f" {Y}Current Plan: {G}Unlimited{RS}")
            else:
                print(f" {Y}Current Plan: {C}Time-Based (Expires: {target_exp}){RS}")

            while True:
                print(f"\n {B}❯ New Plan for {target_name}:")
                print(f" {W}[1] Unlimited [2] Time [0] Cancel{RS}")
                p = input(f" {C}❯ Choice: {RS}").strip()
                if p == '1':
                    new_e = "unlimited"
                    break
                if p == '2':
                    dur = input(f" {Y}❯ New Duration (1h, 1d, 1m): {RS}").lower()
                    new_e = parse_duration(dur)
                    if new_e != "error":
                        break
                if p == '0':
                    break
            else:
                continue

            user_data = {"name": target_name, "expiry": new_e}
            requests.put(f"{BASE_URL}/{target_id}.json", json=user_data)

            if new_e == "unlimited":
                print(f" {G}[✔] {target_name} is now UNLIMITED user!{RS}")
            else:
                print(f" {G}[✔] {target_name} plan updated! Expires: {new_e}{RS}")

            print(f"\n {Y}❯ Update another user? (y/n): {RS}")
            again = input().strip().lower()
            if again != 'y':
                break
        else:
            print(f" {R}[!] Invalid selection!{RS}")
            time.sleep(1)

# ==================== 3. VIEW ALL USERS ====================
def view_all_users():
    draw_header("ALL USERS", C)

    try:
        response = requests.get(f"{BASE_URL}.json")
        if response.status_code != 200:
            print(f"\n {R}❯ Cannot connect to database.{RS}")
            input(f"\n {Y}❯ Press [ENTER] to return...{RS}")
            return
        data = response.json()
        if not data:
            print(f"\n {R}❯ No active users found.{RS}")
            input(f"\n {Y}❯ Press [ENTER] to return...{RS}")
            return
    except:
        print(f"\n {R}❯ Connection Error.{RS}")
        input(f"\n {Y}❯ Press [ENTER] to return...{RS}")
        return

    users = []
    for uid, val in data.items():
        if isinstance(val, dict):
            name = val.get('name', 'Unknown')
            expiry = val.get('expiry', 'unlimited')
        else:
            name = str(val)
            expiry = 'unlimited'
        users.append((uid, name, expiry))

    users.sort(key=lambda x: (x[2] == "unlimited", x[1]))

    print(f"\n {W}──────────────────────────────────────────────────────────{RS}")
    print(f" {W}  #    Name                 Type        Expiry/Status       Device ID{RS}")
    print(f" {W}──────────────────────────────────────────────────────────{RS}")

    for idx, (uid, name, expiry) in enumerate(users, 1):
        if expiry == "unlimited":
            type_str = f"{G}UNLIMITED{RS}"
            exp_display = f"{G}LIFETIME{RS}"
        else:
            type_str = f"{C}TIME-BASED{RS}"
            exp_display = get_expiry_status(expiry)

        print(f"  {W}[{idx:02}]{RS} {G}{name:<18}{RS} {type_str:<11} {exp_display:<18} {uid[:12]}...")

    print(f" {W}──────────────────────────────────────────────────────────{RS}")
    input(f"\n {Y}❯ Press [ENTER] to return...{RS}")

# ==================== 4. REMOVE USER ====================
def remove_user_ui():
    while True:
        draw_header("REMOVE DATABASE ENTRY", R)

        try:
            response = requests.get(f"{BASE_URL}.json")
            if response.status_code != 200:
                print(f" {R}[!] Cannot connect to database!{RS}")
                time.sleep(1.5)
                return
            data = response.json()
            if not data:
                print(f" {R}[!] Database Empty!{RS}")
                time.sleep(1.5)
                return
        except:
            print(f" {R}[!] Connection Error!{RS}")
            time.sleep(1.5)
            return

        users = []
        for uid, val in data.items():
            if isinstance(val, dict):
                name = val.get('name', 'Unknown')
                expiry = val.get('expiry', 'unlimited')
            else:
                name = str(val)
                expiry = 'unlimited'
            users.append((uid, name, expiry))

        users.sort(key=lambda x: (x[2] == "unlimited", x[1]))

        print(f"\n {W}──────────────────────────────────────────────────────────{RS}")
        print(f" {W}  Available users:{RS}")
        print(f" {W}──────────────────────────────────────────────────────────{RS}")
        for idx, (uid, name, expiry) in enumerate(users, 1):
            if expiry == "unlimited":
                type_tag = f"{G}UNLIMITED{RS}"
            else:
                type_tag = f"{C}TIME{RS} ({get_expiry_status(expiry)}){RS}"
            print(f"  {W}[{idx:02}]{RS} {G}{name:<20}{RS} {type_tag} | ID: {uid[:10]}...")
        print(f" {W}──────────────────────────────────────────────────────────{RS}")

        sel = input(f"\n {R}❯ Select No to Remove (or 0 to exit): {RS}").strip()
        if sel == '0':
            break

        if sel.isdigit() and 1 <= int(sel) <= len(users):
            target_id, target_name, target_exp = users[int(sel)-1]
            user_type = "UNLIMITED" if target_exp == "unlimited" else "TIME-BASED"
            type_color = G if target_exp == "unlimited" else R

            print(f" {type_color}❯ User Type: {user_type}{RS}")
            confirm = input(f" {R}❯ Are you sure to remove {target_name}? (y/n): {RS}").strip().lower()

            if confirm == 'y':
                requests.delete(f"{BASE_URL}/{target_id}.json")
                requests.delete(f"{KILL_LIST_URL}/{target_id}.json")
                requests.delete(f"{KILL_LIST_URL}/{target_id}_name.json")
                print(f" {G}[✔] {target_name} ({user_type}) Removed!{RS}")
            else:
                print(f" {Y}[!] Cancelled.{RS}")

            print(f"\n {Y}❯ Remove another user? (y/n): {RS}")
            again = input().strip().lower()
            if again != 'y':
                break
        else:
            print(f" {R}[!] Invalid selection!{RS}")
            time.sleep(1)

# ==================== 5. KILL & UNKILL CONTROL ====================
def termination_control():
    while True:
        draw_header("TERMINATION CONTROL", R)
        print(f"  {W}1.{RS} {R}KILL (Lock Script Access){RS}")
        print(f"  {W}2.{RS} {G}UNKILL (Unlock Script Only){RS}")
        print(f"  {W}3.{RS} {C}View Killed List{RS}")
        print(f"  {W}0.{RS} Back to Main Menu")
        print(f" {W}──────────────────────────────────────────────────────────{RS}")

        opt = input(f" {Y}❯ Choice: {RS}").strip()

        if opt == '1':
            try:
                response = requests.get(f"{BASE_URL}.json")
                if response.status_code != 200 or not response.json():
                    print(f" {R}No active users.{RS}")
                    time.sleep(1.2)
                    continue
                data = response.json()
            except:
                print(f" {R}Connection error.{RS}")
                time.sleep(1.2)
                continue

            users = []
            for uid, val in data.items():
                name = val.get('name', 'Unknown') if isinstance(val, dict) else str(val)
                expiry = val.get('expiry', 'unlimited') if isinstance(val, dict) else 'unlimited'
                users.append((uid, name, expiry))

            draw_header("SELECT TARGET TO KILL", R)
            print(f"\n {W}──────────────────────────────────────────────────────────{RS}")
            for i, (uid, name, expiry) in enumerate(users, 1):
                type_tag = f"{G}UNLIMITED{RS}" if expiry == "unlimited" else f"{C}TIME{RS}"
                print(f"  {W}[{i:02}]{RS} {G}{name:<15}{RS} {type_tag} | ID: {uid[:10]}...")
            print(f" {W}──────────────────────────────────────────────────────────{RS}")

            sel = input(f"\n {R}❯ Kill No: {RS}").strip()
            if sel.isdigit() and 1 <= int(sel) <= len(users):
                tid, tname, _ = users[int(sel)-1]
                confirm = input(f" {R}❯ Confirm kill {tname}? (y/n): {RS}").strip().lower()
                if confirm == 'y':
                    requests.put(f"{KILL_LIST_URL}/{tid}.json", json=True)
                    requests.put(f"{KILL_LIST_URL}/{tid}_name.json", json=tname)
                    requests.delete(f"{BASE_URL}/{tid}.json")
                    print(f"\n {G}[✔] {tname} Access Revoked!{RS}")
                else:
                    print(f" {Y}[!] Cancelled.{RS}")
                time.sleep(1.5)

        elif opt == '2':
            try:
                k_list = requests.get(f"{KILL_LIST_URL}.json").json()
                if not k_list:
                    print(f" {R}No locked users found.{RS}")
                    time.sleep(1.2)
                    continue
            except:
                print(f" {R}Connection error.{RS}")
                time.sleep(1.2)
                continue

            locked_ids = [k.replace("_name", "") for k in k_list.keys() if k.endswith("_name")]
            if not locked_ids:
                print(f" {R}No locked users found.{RS}")
                time.sleep(1.2)
                continue

            draw_header("RESTORE SCRIPT ACCESS", G)
            print(f"\n {W}──────────────────────────────────────────────────────────{RS}")
            for i, tid in enumerate(locked_ids, 1):
                name = k_list.get(f"{tid}_name", "Unknown")
                print(f"  {W}[{i:02}]{RS} {G}{name:<15}{RS} | ID: {tid[:10]}...")
            print(f" {W}──────────────────────────────────────────────────────────{RS}")

            sel = input(f"\n {G}❯ Unlock No: {RS}").strip()
            if sel.isdigit() and 1 <= int(sel) <= len(locked_ids):
                tid = locked_ids[int(sel)-1]
                name = k_list.get(f"{tid}_name", "Unknown")
                confirm = input(f" {G}❯ Confirm unlock {name}? (y/n): {RS}").strip().lower()
                if confirm == 'y':
                    requests.delete(f"{KILL_LIST_URL}/{tid}.json")
                    requests.delete(f"{KILL_LIST_URL}/{tid}_name.json")
                    print(f"\n {G}[✔] {name} Script Unlocked!{RS}")
                    print(f" {Y}[!] Add {name} back to whitelist to reactivate.{RS}")
                else:
                    print(f" {Y}[!] Cancelled.{RS}")
                time.sleep(1.5)

        elif opt == '3':
            try:
                k_list = requests.get(f"{KILL_LIST_URL}.json").json()
                if not k_list:
                    print(f" {R}No killed users found.{RS}")
                    time.sleep(1.5)
                    continue

                draw_header("KILLED USERS LIST", R)
                killed = []
                for k, v in k_list.items():
                    if k.endswith("_name"):
                        killed.append((k.replace("_name", ""), v))

                if killed:
                    print(f"\n {W}──────────────────────────────────────────────────────────{RS}")
                    for i, (tid, name) in enumerate(killed, 1):
                        print(f"  {W}[{i:02}]{RS} {R}{name:<15}{RS} | ID: {tid[:10]}...")
                    print(f" {W}──────────────────────────────────────────────────────────{RS}")
                    print(f"\n {Y}Total: {len(killed)} killed users{RS}")
                else:
                    print(f" {R}No killed users found.{RS}")
                input(f"\n {Y}❯ Press [ENTER] to return...{RS}")
            except:
                print(f" {R}Connection error.{RS}")
                time.sleep(1.5)

        elif opt == '0':
            break

# ==================== 6. MESSAGE CENTER ====================
def update_messages():
    while True:
        draw_header("MESSAGE CONTROL CENTER", P)
        print(f"  {W}1.{RS} Set Global Message")
        print(f"  {W}2.{RS} Send Private Message")
        print(f"  {W}3.{RS} Clear Global Message")
        print(f"  {W}4.{RS} Clear Private Message")
        print(f"  {W}5.{RS} Clear All Messages")
        print(f"  {W}6.{RS} View Current Messages")
        print(f"  {W}0.{RS} Back")
        print(f" {W}──────────────────────────────────────────────────────────{RS}")
        sub = input(f"\n {Y}❯ Choice: {RS}").strip()

        if sub == '1':
            msg = input(f"\n {C}❯ New Global Message: {RS}").strip()
            if msg:
                requests.put(NOTICE_URL, json=msg)
                print(f" {G}✓ Global message set!{RS}")
            else:
                requests.put(NOTICE_URL, json="None")
                print(f" {Y}✓ Global message cleared!{RS}")
            time.sleep(1)

        elif sub == '2':
            try:
                response = requests.get(f"{BASE_URL}.json")
                if response.status_code != 200 or not response.json():
                    print(f" {R}No users found!{RS}")
                    time.sleep(1.5)
                    continue
                data = response.json()
            except:
                print(f" {R}Connection error!{RS}")
                time.sleep(1.5)
                continue

            users = []
            for uid, val in data.items():
                name = val.get('name', 'Unknown') if isinstance(val, dict) else str(val)
                expiry = val.get('expiry', 'unlimited') if isinstance(val, dict) else 'unlimited'
                users.append((uid, name, expiry))

            draw_header("SELECT USER", C)
            print(f"\n {W}──────────────────────────────────────────────────────────{RS}")
            for i, (uid, name, expiry) in enumerate(users, 1):
                type_tag = f"{G}UNLIMITED{RS}" if expiry == "unlimited" else f"{C}TIME{RS}"
                print(f"  {W}[{i:02}]{RS} {G}{name:<15}{RS} {type_tag} | ID: {uid[:10]}...")
            print(f" {W}──────────────────────────────────────────────────────────{RS}")

            sel = input(f"\n {Y}❯ Select User: {RS}").strip()
            if sel.isdigit() and 1 <= int(sel) <= len(users):
                tid, u_name, _ = users[int(sel)-1]
                msg = input(f" {C}❯ Message for {u_name}: {RS}").strip()
                if msg:
                    requests.put(f"{INDIVIDUAL_MSG_URL}/{tid}.json", json=msg)
                    print(f" {G}✓ Private message sent to {u_name}!{RS}")
                else:
                    requests.delete(f"{INDIVIDUAL_MSG_URL}/{tid}.json")
                    print(f" {Y}✓ Private message cleared for {u_name}!{RS}")
                time.sleep(1)

        elif sub == '3':
            confirm = input(f" {R}❯ Clear GLOBAL message? (y/n): {RS}").strip().lower()
            if confirm == 'y':
                requests.put(NOTICE_URL, json="None")
                print(f" {G}✓ Global message cleared!{RS}")
            time.sleep(1)

        elif sub == '4':
            try:
                msgs = requests.get(f"{INDIVIDUAL_MSG_URL}.json").json()
                if not msgs:
                    print(f" {R}No private messages found!{RS}")
                    time.sleep(1.5)
                    continue
            except:
                print(f" {R}No private messages found!{RS}")
                time.sleep(1.5)
                continue

            m_list = list(msgs.keys())
            draw_header("REMOVE PRIVATE MESSAGE", R)
            print(f"\n {W}──────────────────────────────────────────────────────────{RS}")
            for i, k in enumerate(m_list, 1):
                print(f"  {W}[{i:02}]{RS} ID: {k[:10]}... | MSG: {str(msgs[k])[:30]}...")
            print(f" {W}──────────────────────────────────────────────────────────{RS}")

            sel = input(f"\n {R}❯ Select No to Remove: {RS}").strip()
            if sel.isdigit() and 1 <= int(sel) <= len(m_list):
                confirm = input(f" {R}❯ Confirm remove? (y/n): {RS}").strip().lower()
                if confirm == 'y':
                    requests.delete(f"{INDIVIDUAL_MSG_URL}/{m_list[int(sel)-1]}.json")
                    print(f" {G}✓ Private message deleted!{RS}")
                time.sleep(1)

        elif sub == '5':
            confirm = input(f" {R}❯ Clear ALL messages? (y/n): {RS}").strip().lower()
            if confirm == 'y':
                requests.delete(f"{INDIVIDUAL_MSG_URL}.json")
                requests.put(NOTICE_URL, json="None")
                print(f" {G}✓ All messages cleared!{RS}")
            time.sleep(1)

        elif sub == '6':
            draw_header("CURRENT MESSAGES", C)
            try:
                global_msg = requests.get(NOTICE_URL).json()
                if global_msg and global_msg != "None":
                    print(f" {G}📢 GLOBAL:{RS} {W}{global_msg}{RS}")
                else:
                    print(f" {Y}📢 GLOBAL: No message{RS}")
            except:
                print(f" {Y}📢 GLOBAL: No message{RS}")

            try:
                private_msgs = requests.get(f"{INDIVIDUAL_MSG_URL}.json").json()
                if private_msgs:
                    print(f"\n {P}📨 PRIVATE MESSAGES:{RS}")
                    for uid, msg in private_msgs.items():
                        print(f"    {W}→{RS} ID: {uid[:10]}... | {msg[:40]}{RS}")
                else:
                    print(f" {Y}📨 PRIVATE: No messages{RS}")
            except:
                print(f" {Y}📨 PRIVATE: No messages{RS}")

            input(f"\n {Y}❯ Press [ENTER] to return...{RS}")

        elif sub == '0':
            break

# ==================== 7. UPDATE SUPPORT LINK ====================
def update_support_link():
    draw_header("UPDATE SUPPORT LINK", C)
    try:
        current = requests.get(CONTACT_URL).json()
        print(f" {W}Current Link: {C}{current if current else 'Not set'}{RS}")
    except:
        print(f" {W}Current Link: {Y}Not set{RS}")

    l = input(f"\n {W}❯ New Telegram Link: {RS}").strip()
    if l:
        requests.put(CONTACT_URL, json=l)
        print(f" {G}✓ Support link updated!{RS}")
    else:
        print(f" {Y}No change made.{RS}")
    time.sleep(1)

# ==================== 8. LIVE DEVICE MONITORING ====================
def check_active_list():
    draw_header("LIVE DEVICE MONITORING", C)

    try:
        response = requests.get(f"{BASE_URL}.json")
        if response.status_code != 200:
            print(f"\n {R}❯ Cannot connect to database.{RS}")
            input(f"\n {Y}❯ Press [ENTER] to return...{RS}")
            return
        data = response.json()
        if not data:
            print(f"\n {R}❯ No active users found.{RS}")
            input(f"\n {Y}❯ Press [ENTER] to return...{RS}")
            return
    except:
        print(f"\n {R}❯ Connection Error.{RS}")
        input(f"\n {Y}❯ Press [ENTER] to return...{RS}")
        return

    unlimit_users = []
    time_users = []
    for uid, val in data.items():
        if isinstance(val, dict):
            name = val.get('name', 'Unknown')
            exp = val.get('expiry', 'unlimited')
        else:
            name = str(val)
            exp = 'unlimited'
        if exp == "unlimited":
            unlimit_users.append((uid, name, exp))
        else:
            time_users.append((uid, name, exp))

    # Unlimited users
    print(f"\n {W}──────────────────────────────────────────────────────────{RS}")
    print(f" {W}  UNLIMITED USERS ({len(unlimit_users)}){RS}")
    print(f" {W}──────────────────────────────────────────────────────────{RS}")
    if unlimit_users:
        for i, (uid, name, exp) in enumerate(unlimit_users, 1):
            print(f"  {W}[{i:02}]{RS} {G}{name:<20}{RS} | {Y}LIFETIME{RS} | ID: {uid[:12]}...")
    else:
        print(f"  {Y}❯ No unlimited users{RS}")

    # Time‑based users
    print(f"\n {W}──────────────────────────────────────────────────────────{RS}")
    print(f" {W}  TIME-BASED USERS ({len(time_users)}){RS}")
    print(f" {W}──────────────────────────────────────────────────────────{RS}")
    if time_users:
        for i, (uid, name, exp) in enumerate(time_users, 1):
            print(f"  {W}[{i:02}]{RS} {G}{name:<20}{RS} | {get_expiry_status(exp)} | ID: {uid[:12]}...")
    else:
        print(f"  {Y}❯ No time-based users{RS}")

    print(f"\n {W}──────────────────────────────────────────────────────────{RS}")
    print(f" {C}📊 TOTAL USERS: {len(unlimit_users) + len(time_users)}{RS}")
    print(f" {G}   ├─ Unlimited: {len(unlimit_users)}{RS}")
    print(f" {B}   └─ Time-Based: {len(time_users)}{RS}")
    input(f"\n {Y}❯ Press [ENTER] to return...{RS}")

# ==================== MAIN DASHBOARD ====================
def main_menu():
    try:
        while True:
            draw_header("RUIJIE TURBO - ADMIN DASHBOARD", B)
            print(f"\n {B}❯ USER MANAGEMENT{RS}")
            print(f"  {W}1.{RS} Add User Entry")
            print(f"  {W}2.{RS} Update User Plan")
            print(f"  {W}3.{RS} {C}View All Users (Combined){RS}")
            print(f"  {W}4.{RS} {R}Remove Database Entry{RS}")
            print(f"  {W}5.{RS} {R}KILL & UNKILL CONTROL{RS}")
            print(f"  {W}6.{RS} {C}Live Device Monitoring{RS}")
            print(f"\n {B}❯ SYSTEM SETTINGS{RS}")
            print(f"  {W}7.{RS} {P}Message Control Center{RS}")
            print(f"  {W}8.{RS} {C}Update Support Link{RS}")
            print(f"  {W}0.{RS} {Y}Exit Admin Manager{RS}")
            print(f" {W}──────────────────────────────────────────────────────────{RS}")

            choice = input(f"\n {Y}❯ Choice: {RS}").strip()

            if choice == '1':
                add_new_user_smart()
            elif choice == '2':
                update_user_plan()
            elif choice == '3':
                view_all_users()
            elif choice == '4':
                remove_user_ui()
            elif choice == '5':
                termination_control()
            elif choice == '6':
                check_active_list()
            elif choice == '7':
                update_messages()
            elif choice == '8':
                update_support_link()
            elif choice == '0':
                print(f"\n {G}Exiting Admin Manager...{RS}")
                sys.exit()
            else:
                print(f" {R}Invalid choice!{RS}")
                time.sleep(1)

    except KeyboardInterrupt:
        print(f"\n {Y}Exiting...{RS}")
        sys.exit()

if __name__ == "__main__":
    main_menu()