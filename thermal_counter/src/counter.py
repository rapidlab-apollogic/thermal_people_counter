import time
import json

from src.utils import get_lines, bbox_to_coords
from src import r


class Person:
    age = 0
    coords = None
    state = None
    init_state = None       


class PeopleCounter:
    def __init__(self):
        self.objects = {}
        # 2 lines counting recommended for environment with huge density of people,
        # prevents from unnecessary counting when someone's on the edge of the line
        self.one_line = True
       
        self.middle_line, self.upper_line, self.lower_line = get_lines(50)

        self.entrance_counter = 0
        self.exit_counter = 0

        self.people_limit = None

        self.update_settings()

    def add_object(self, ID):
        self.objects[ID] = Person()
    
    def age_all_objects(self):
        # Executed on each frame. Increases age of all objects. If age reaches threshold (person disappeared for a some time) delete from dict
        for id in list(self.objects.keys()):
            self.objects[id].age += 1
            if self.objects[id].age > 50:
                del self.objects[id]
    
    def update_settings(self):
        # Read data from redis
        data_settings = r.hmget("settings", "oneLine", "linePosition")
        data_counter = r.hmget("counter", "entered", "left")

        self.one_line = bool(int(data_settings[0])) # hysteresis
        line_position = int(data_settings[1]) # percentage value of threshold line position

        #  Compute lines position based on updated settings
        self.middle_line, self.upper_line, self.lower_line = get_lines(line_position)

        # Read counting state from redis
        self.entrance_counter = int(data_counter[0])
        self.exit_counter = int(data_counter[1])

        self.people_limit = int(r.hget("general", "limit"))


    def check_people_limit(self):
        if self.entrance_counter - self.exit_counter > self.people_limit:
            notification = {
                "type":"info", # alert
                "timestamp": int(time.time()),
                "message": f"Limit of people inside the building has beed exceeded ({self.entrance_counter})",
                "srcPath":""
            }

            r.rpush("notification", json.dumps(notification))

    def update_state(self, id, bbox):
        # Add person to dict if appeared for the first time
        if not id in self.objects:
            self.add_object(id)

        # Get object from dict
        person = self.objects[id]

        # Convert bbox to position (x,y)
        person.coords = bbox_to_coords(bbox)

        # Count person if
        self.count(person)

        person.age = 0

    def count(self, person):
        state = person.state
        init_state = person.init_state
        position = person.coords[1] # index 0 for counting left-right (along x), 1 for up-down (along y)

        self.check_autoreset()

        if self.one_line:
            # Set person direction before counting
            if state is None:
                # When person comes from bottom
                if position <= self.middle_line:
                    state = 0
                # When person comes from top
                elif position > self.middle_line:
                    state = 1

            if state == 0 and position > self.middle_line:
                self.exit_counter += 1
                state = 1
                r.hset("counter", mapping={"entered":self.entrance_counter, "left":self.exit_counter})
                self.check_people_limit()

            elif state == 1 and position <= self.middle_line:
                self.entrance_counter += 1
                state = 0
                r.hset("counter", mapping={"entered":self.entrance_counter, "left":self.exit_counter})
                self.check_people_limit()

            # Update new state
            person.state = state

        else:        
            if state is None:
                # NOTE: Why do we need init state?
                # Algorithm counts people that leave middle/center area (state 1)
                # In some cases people might enter the room, get into center area and get back reaching previous state
                # therefore algorithm would count them leave despite they didn't even enter the room.
                # Init state remembers first state of appearance

                # When person comes from bottom
                if position < self.upper_line:
                    state = 0
                    init_state = 0
                elif self.upper_line <= position <= self.lower_line:
                    state = 1
                    init_state = 1
                # When person comes from top
                elif position > self.lower_line:
                    state = 2
                    init_state = 2

            if state == 0 or state == 2:
                if self.upper_line <= position <= self.lower_line:
                    # Person appeared in center area
                    # Person will be counted after leaving this area
                    state = 1

            # Check if tracking person enters (leaves center area)
            elif state == 1:
                if position > self.lower_line and init_state != 2:
                    self.exit_counter += 1
                    state = 2
                    init_state = 2
                    
                    r.hset("counter", mapping={"entered":self.entrance_counter, "left":self.exit_counter})
                    self.check_people_limit()

                elif position < self.upper_line and init_state != 0:
                    self.entrance_counter += 1
                    state = 0
                    init_state = 0
                    r.hset("counter", mapping={"entered":self.entrance_counter, "left":self.exit_counter})
                    self.check_people_limit()
            
            # Update new state
            person.state = state
            person.init_state = init_state

    def check_autoreset(self):
        data_counter = r.hmget("counter", "clear")
        if int(data_counter[0]):
            self.exit_counter = 0
            self.entrance_counter = 0
            r.hset("counter", mapping={'clear': 0})
