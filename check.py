#!/usr/bin/env python3
"""Confirm the Instagram token works. Posts nothing."""
from post import call

me = call("GET", "me", fields="user_id,username")
print("Instagram token OK for @" + me.get("username", "?"))
