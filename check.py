#!/usr/bin/env python3
"""Confirm the token and account ID work. Posts nothing."""
from post import account_id, call

me = call("GET", account_id(), fields="username")
print("Instagram token OK for @" + me.get("username", "?"))
