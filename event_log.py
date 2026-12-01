#Written by Youssouf Tive Madi
import queue

class EventLog:
    def __init__(self):
        #stores events waiting to be processed.
        self.event_queue = queue.Queue()
        self.history = []

    def add_event(self, event_type, message):
        event = {
            "type": event_type,
            "message": message
        }
        #adds new event to the back of the queu
        self.event_queue.put(event)

    def process_events(self):
        while True:
            #gets and removed the oldest event
            event = self.event_queue.get()
            if event == None:
                self.event_queue.task_done()
                break
            self.history.append(event)
            print("Game Event:", event["message"])
            self.event_queue.task_done()

    def display(self):
        #shows history
        for event in self.history:
            print(event["message"])


#demo
def main():
    game_log = EventLog()

    game_log.add_event("door", "Player 1 completed a combat door.")
    game_log.add_event("chest", "Player 2 opened a chest.")
    game_log.add_event("score", "Player 1 earned 200 score.")
    #stops taking in
    game_log.event_queue.put(None)

    game_log.process_events()
    print("Event History:")
    game_log.display()

if __name__ == "__main__":
    main()