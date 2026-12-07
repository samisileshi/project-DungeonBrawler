# Dungeon Brawler

## The application

We're creating a 2-player, local or online turn-based dungeon crawler. Players will compete to collect loot, level up, and raise their score to increase the chances of finding an Escape Sigil before their opponent, or before the timer runs out.

## The team

| Full name               | GitHub username       |
|-------------------------|-----------------------|
|Samuel Sileshi Nemomissa | @samisileshi          |
|Youssouf Tive Madi       | @youss1234            |
|Ibrahim Waqar Mian       | @IbrahimMain08        |
|Wilson Huang             | @Willyfrys    |
|Obaidullah Ahmad         | @obaidullahahmad-maker|


Note:  Be sure to [add all of the group members to as collaborators on this repository](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository).

<!-- Fill this in at Milestone 0. Teams of four: delete the fifth row.
     The GitHub username must be the one that authors your commits, so your work in the
     history can be matched to you - check yours with:  git log --format='%an <%ae>'
     Who owns which slice, and what each member contributed, go in CONTRIBUTIONS.md. -->

## Running it

Python 3.10+ and the standard library only.

```
python main.py
```

Options: `-d rookie|adventurer|"dungeon master"` (difficulty), `-e 10` (escape door chance %),
`-t 30` (dungeon time limit in minutes), `--p1 NAME --p2 NAME`, `--server HOST:PORT`.

**Online (two or more games at once):**

```
python server.py --port 5050                                # 1. start the shared server
python main.py --server localhost:5050 --p1 Sam --p2 Wil    # 2. each game, in its own terminal / computer
python client.py --server localhost:5050                    # optional: just view the online leaderboard
```

If the server is not running, the game says so and plays offline.

## Design

**How the pieces fit together**

- **Engine (`main.py`)** builds the dungeon with `dungeon_map.py`, turns it into a `board`
  (one dict per room: exits, item, shop, room type), and runs the hot-seat turn loop with
  `game_state.GameState`. Every feature module is called from that loop:
  - movement / selection / inspection / inventory / economy / playerstats (Wilson)
  - door, escape_sys, chests (Youssouf)
  - dungeon_map, timers, pause_logic (Ibrahim)
  - combat, combat_entities, combat_parry, combat_net (Samuel)
  - surprises (Obaidullah)
- **Players** are `playerstats.Player` objects. Every feature reads and writes the same
  objects, so a sword bought in the shop raises combat damage, and a fight's coins show up in
  the shop.
- **Storage (JSON files):**
  - `items.json`: shop items.
  - `combat_enemies.json`: enemy stats.
  - `surprises_save.json`: surprise history, loaded at start and saved at the end.
- **Server / client:**
  - `server.py` is a TCP server that speaks one JSON message per line and runs one thread per
    connected game.
  - Each feature adds its own `HANDLERS` dict (see `combat_net.py`), and `client.py` gives
    every feature `request(dict) -> dict`.
  - Shared server data is guarded with a `threading.Lock`.

### Combat (Samuel - F9-F12)

Opening a door from **[2] Select Tile** in `main.py` calls `combat.fight_door(...)`. The fight
reads the real `playerstats.Player` (HP, attack/defense including gear, focus, healing items),
uses `timers.Timer` as the room time limit, marks the `door.Door` as completed or failed, and
writes HP, focus, coins, renown and kill counts back to the player. A win counts towards the
doors needed for the escape door.

- `combat.py` runs the fight, `combat_entities.py` holds the fighter classes and loads
  `combat_enemies.json`, and `combat_parry.py` handles the timed ENTER parry.
- **Data structure:** turn order is a queue (`collections.deque`). The fighter at the front
  acts, then goes to the back. A knocked-out fighter is not put back.
- **Algorithm (greedy):** `greedy_action` (the **[5] Auto** move) picks the best move for this
  turn only: finish the enemy if one hit can, drink a potion if the next hit could knock you
  out, otherwise do the most damage. The enemy also targets the hero with the lowest HP.
- **Big-O:** each greedy choice checks a fixed number of moves, so it is **O(1)**. Picking a
  target is **O(h)** for *h* heroes (at most 2). Each queue turn is O(1) (`popleft` / `append`),
  so a fight of *t* turns costs **O(t)**. That is instant for a terminal game. The greedy
  choice is not guaranteed to be the best over the whole fight (it never plans ahead), but it
  needs no search.
- **Sockets + concurrency (`combat_net.py`):** every fight sends a `combat_report` message,
  and the damage chips away at one **world boss** shared by every connected game.
  - Whoever lands the final blow gets +150 renown and +50 coins. The boss then respawns 25%
    stronger.
  - `combat_status` returns the boss, the top-5 damage leaderboard and the recent fights.
  - Each client is handled on its own server thread, and one lock makes "subtract HP / check
    for the final blow" happen as one step. Two games hitting at the same moment can't lose a
    hit or both claim the kill. This was tested with 2 clients × 200 hits at the same time:
    every hit was counted.
  - Building the leaderboard sorts *p* players: **O(p log p)**.
- Practice fight without the full game: `python combat.py --enemy boss --round 3 --coop`

### Youssouf's Features (Doors, Chests, Event Log)

The door and chest features are called from the main game loop in `main.py`. When a player enters a chest room, `open_chest()` displays the available rewards and lets the player choose one. The reward is applied to the player's actual `playerstats.Player` , so changes to HP, attack, or defense are applied to the rest of the game.

- **Event log (`event_log.py`):** `main.py` creates an `EventLog` when the game starts and runs `process_events()` in a backgroung thread. Door attempts, opened chests, and new rounds are added to the event log as they happen and  then the events are displayed while the game is running, and the complete history is displayed at the end.
- **Data structure (queue):** The event logs use `queue.Queue()` to hold pending events. I chose to use a queue because it is FIFO, meaning the oldest event is processed first. This keeps the event history in the order that things happened during the game. The processed events are also stored in a history list.
- **Concurrency (`event_log.py`):** the background thread processes events while the main game continues running. This means that the game isn't stopped when an event is added. The queue also safely handles events being added while the background thread processes them.
- **Sockets and concurrency (`chest_net.py`):** when the game is started with `--server`, `main.py` sends a `chest_choice` request to the server through `client.py`. The request is sent to `chest_net.py` and checks if the chest was already been claimed. A shared dictionary stores chest claims, and a `threading.Lock` protects the checking and claiming operations. If two claims happen at the same time for a chest, only the first request to get the lock can claim it. After the claim, `main.py` applies the selected reward to the player's stats and adds event to the event log.
- **Algorithm (greedy):** `recommend_reward()` in `chests.py` checks the available rewards and evaluates them based on the player's current stats. It looks at the missing HP for the Health Potion to make sure theres no overhealing, and the player's attack and defense when evaluating the Sword and Shield. It recommends the reward with the highest immediate value based. In the game loop this method is called when a player opens a chest and it displays the recommendation before the player chooses.
- **Big-O:** if there are *n* available rewards, the greedy algorithm checks each reward once and keeps track of the highest-valued one. This makes the greedy algorithm **O(n)**. There currently are three rewards, it only checks three options, so it's very quick. The algorithm is greedy because it makes the best immediate choice based on the player's current stats, without thinking of what might be useful for the next door fight.



## Required Files

| File | What it is |
|------|------------|
| [`MILESTONES.md`](MILESTONES.md) | **the project requirements** - all four milestones, what's due when |
| [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md) | who owns which slice, and which commit proves each member did each topic |
| [`AI-USAGE.md`](AI-USAGE.md) | the AI policy, and your team's disclosure |
| [Team planning doc](https://docs.google.com/document/d/18wfBg2EickYXuJv-wgNtfbcqCjU2-CmAEXHq6eLfEoc/edit) | full game design and the feature claim list for each milestone (Google Doc) |

> **This file is yours.** The sections above are part of your Milestone 0 write-up - fill
> them in together, and fill in the slices table in `CONTRIBUTIONS.md` at the same time.
> From Milestone 1 on, grow "The application" and "Running it" into a real README for your
> project, and keep the team table, the tech plan, and these pointers.
