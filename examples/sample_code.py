"""Sample code with intentional issues to demonstrate CodeReviewAgent."""
import pickle
import os

API_KEY = "sk-1234567890abcdef"
PASSWORD = "admin123"


def load_user_data(filename):
    with open(filename, "rb") as f:
        data = pickle.loads(f.read())
    return data


def execute_query(user_input):
    query = "SELECT * FROM users WHERE name = '%s'" % user_input
    return query


def process_items(items):
    result = ""
    for item in items:
        for sub in item:
            result += str(sub)
    return result


def deeply_nested(data):
    if data:
        if isinstance(data, dict):
            for key in data:
                if data[key]:
                    for item in data[key]:
                        if item > 0:
                            print(item)
