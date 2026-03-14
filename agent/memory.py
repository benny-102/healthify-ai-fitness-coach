# agent/memory.py

class UserMemory:
    def __init__(self):
        self.profile = {}
        self.state = "start"

    def update_profile(self, key, value):
        self.profile[key] = value

    def has(self, key):
        return key in self.profile

    def reset(self):
        self.profile = {}
        self.state = "start"
