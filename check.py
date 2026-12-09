#!/usr/bin/env python3
"""Confirm the token reaches Instagram and the Facebook Page. Posts nothing."""
from post import account_id, call, page_id, page_token

me = call("GET", account_id(), fields="username")
print("Instagram OK: @" + me.get("username", "?"))
page = page_id()
info = call("GET", page, page_token(page), fields="name")
print("Facebook Page OK: " + info.get("name", "?"))
