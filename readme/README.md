#Youssouf's slices

This readme describes the game-state, event, chest, player, and socket elements in the project after Milestone 3.

## `game_state.py`

`GameState` holds two players, starts the round counter at 1, and tracks whether the game is over. Call `next_round()` to increment the round, `end_game()` to end the game, and `is_game_over()` to check the flag, with it starting as `False`.

## `event_log.py`

`EventLog` records game events and prints them as they are processed. Each event contains a `type` and a `message`.

### Data structure and behavior

Pending events are stored in Python's thread-safe `queue.Queue`, which is a FIFO as the oldest event added is the next one processed. `process_events()` repeatedly removes events from the front, appends each event to the `history` list, and prints its message. A `None` value is the stop signal; it is seen but not saved. `display()` prints the message history.

### How to use it

Create one `EventLog` and call `add_event(type, message)` to register an event. Run `process_events()` in a worker thread while events are being added; to stop that worker, enqueue `None` with `event_queue.put(None)`. Call `display()` to print processed history. The `main()` in this module demonstrates this sequence.

## `chests.py`

`Chest` holds three rewards (health, attack, and defense), lets a player claim one reward, and tracks whether the chest has already been opened and by whom. A lock protects chest access so two concurrent requests cannot both claim it.

### Recommended reward algorithm

`recommend_reward(player)` scores each reward using the player's current stats, then returns the reward with the highest score:

- Health is worth the smaller of the potion amount and the player's missing health, so excess healing does not increase its score.
- Attack is scored as `amount / (attack + 1)`, for players with lower attack.
- Defense is scored as `amount / (defense + 1)`, for players with lower defense.

This is a greedy algorightm to make the choice because it evaluates each available reward using its immediate value and recommends the best one, without searching future turns or combinations. For `n` rewards, it takes O(n) time because it makes one pass, and O(1) extra space because it only keeps the current best reward and score. Here its done three times which is small. The recommendation is just an advice and the player can choose any reward.

### How to use it

Create a `Chest` and call `show_rewards(player)` to display the choices and mark the recommendation. Call `access_chest(player, choice, game_log)` with a choice from 1 through 3 to award it. On a successful claim, the chest is marked opened and an event is added to the `EventLog`. `to_dict()` and `from_dict()` provide a basic dictionary representation for saving and restoring chest data.

`Player` initializes current health (`hp`) to `max_hp`. `Chest` reads and updates the player's `stats["attack"]` and `stats["defense"]` entries directly, matching how those values are stored by `Player`.

## `player.py`

`Player` stores a player's name, current and maximum health, score, sigils, completed-door count, inventory, and attack/defense values in `stats`. `add_score(amount)` updates the score and derives sigils at one per 200 score. `add_item(item)` adds an item to inventory, and `display()` returns a dictionary of the player's main details.

## `server.py`

Its a TCP server listens on `127.0.0.1 and 50007`. It accepts JSON client messages and handles the `chest_choice` which is an action from a dict coming fron client.py, by looking up the named player and chest, then passing the choice to `Chest.access_chest()`. The response is sent back to the client encoded as text.

### How to use it

Start the server from the project root:

The demo in server.py creates two players, one chest (`chest1`), and an `EventLog`. The server starts a daemon thread to process queued game events, then starts a separate thread for each connected client so clients can be served concurrently. The server imports and uses `Player`, `Chest`, and `EventLog`. `Chest` adds a log event when a reward is claimed.

## `client.py`

The client sends a JSON `chest_choice` request containing a player name, chest name, and numeric choice to the server at `127.0.0.1:50007`, then prints the server's reply. It uses Python's `socket` and `json` modules; it does not import the game's other modules.

### How to use it

With the server running in one terminal, run the client in another terminal:

The demo sends choice `2` for `Player 1` at `chest1` but in the main we will make it so the player chooses the choice.