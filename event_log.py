# Written by Youssouf Tive Madi
from queue import Queue

class EventLog :
    def __init__(self : EventLog) -> None :
        #stores events waiting to be processed.
        self.event_queue : Queue[dict[str, str]] = Queue()
        self.history : list[dict[str, str]] = []

    def add_event (self : EventLog, event_type : str, message : str) -> None :
        event : dict[str, str] = {"type"    : event_type,
                                  "message" : message}
        # adds new event to the back of the queu
        self.event_queue.put(event)

    def process_events(self : EventLog) -> None :
        while True :
            # gets and removed the oldest event
            event : dict[str, str] = self.event_queue.get()

            if not event :
                self.event_queue.task_done()
                break

            self.history.append(event)
            print("Game Event:", event["message"])
            self.event_queue.task_done()

    def display(self : EventLog) -> None :
        # shows history
        for event in self.history :
            print(event["message"])

# demo
if __name__ == "__main__" :
    game_log : EventLog = EventLog()

    game_log.add_event("door", "Player 1 completed a combat door.")
    game_log.add_event("chest", "Player 2 opened a chest.")
    game_log.add_event("score", "Player 1 earned 200 score.")
    # stops taking in
    game_log.event_queue.put(None)

    game_log.process_events()
    print("Event History:")
    game_log.display()