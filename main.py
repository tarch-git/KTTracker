#TODOs - Add teams as data so I don't have to manually type <- Not needed due to editing, plus allows for unique naming of same teams
#More graphics? <- Later
#Ability to edit data in-program <- Donesies
#Move winrate percentage to graph? <- Allows graph to have it's own niche, so don't need
#Long-shot: Ability to add actual roster, would have to be done w/ team as data <- Maybe in the future
#Fix demo bug <- Finally found, caused by having files (usually matches.csv) open while using the program. Added text to error to say what was happening. Shoutout to the Crash Family.
import json
import csv
import os
from datetime import date
import matplotlib.pyplot as plt

#Class (Player)
class Player:
    def __init__(self, player_id, name):
        self.player_id = player_id
        self.name = name
        self.teams = []
        self.wins = 0
        self.losses = 0

    def add_win(self):
        self.wins += 1

    def add_loss(self):
        self.losses += 1

    def add_team(self, team):
        self.teams.append(team)

    def get_win_rate(self):
        total = self.wins + self.losses
        if total == 0:
            return 0
        return (self.wins / total) * 100

#Input and output files
DATA_FOLDER = "data"
PLAYER_FILE = os.path.join(DATA_FOLDER, "players.json")
MATCH_FILE = os.path.join(DATA_FOLDER, "matches.csv")

#Dictionaries and Lists
players = {} #Dict because it's mapping info to ID
matches = [] #List because it's simply storing records

#Loading from file
def load_data():
    global players, matches
    #Check file exists/create files
    if not os.path.exists(DATA_FOLDER):
        os.makedirs(DATA_FOLDER)

    try:
        with open(PLAYER_FILE, "r") as file:
            player_data = json.load(file)
            for player_id, data in player_data.items():
                player = Player(player_id, data["name"])
                player.teams = data.get("teams", [])
                players[player_id] = player

    except FileNotFoundError:
        save_players()

    except (json.JSONDecodeError, KeyError, TypeError):
        print("Error reading player data.")

    try:
        with open(MATCH_FILE, "r", newline="") as file:
            reader = csv.DictReader(file)

            required_columns = {
                "match_id", "date", "player_id",
                "team", "result", "winner_id"}

            if not required_columns.issubset(set(reader.fieldnames or [])):
                print("Match CSV has an invalid format.")
            else:
                for row in reader:
                    if row["player_id"] in players:
                        matches.append(row)

    except FileNotFoundError:
        save_matches()

    except (csv.Error, OSError):
        print("Error reading match data.")

    #Adding previously recorded teams in matches to player rosters (Used for testing)
    for match in matches:
        player = players.get(match["player_id"])

        if player and match["team"] not in player.teams:
            player.add_team(match["team"])

    save_players()
    update_records()

#Saving player to file
def save_players():
    player_data = {}

    for player_id, player in players.items():
        player_data[player_id] = {
            "name": player.name,
            "teams": player.teams}

    try:
        with open(PLAYER_FILE, "w") as file:
            json.dump(player_data, file, indent=4)
#Had to split these, can't have files open (Crash family can rest finally)
    except PermissionError as error:
        print("players.json is currently open or inaccessible.")
    except OSError as error:
        print("Could not save player data. This may be due to players.json being currently open or inaccessible.")

#Save matches to file
def save_matches():
    try:
        with open(MATCH_FILE, "w", newline="") as file:
            fieldnames = [
                "match_id",
                "date",
                "player_id",
                "team",
                "result",
                "winner_id"]

            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(matches)

    except OSError as error:
        print("Could not save match data. This may be due to matches.csv being currently open or inaccessible.")
        print("If this is due to an action from the Manage Data submenu, you may ignore this error") #Don't ask me why, it just works
    except PermissionError as error:
        print("matches.csv is currently open or inaccessible.")

#Updating player records
def update_records():
    for player in players.values():
        player.wins = 0
        player.losses = 0

    for match in matches:
        player_id = match["player_id"]

        if player_id in players:
            if match["result"] == "Win":
                players[player_id].add_win()

            elif match["result"] == "Loss":
                players[player_id].add_loss()

#Id generation (Used for if players with same name)
def generate_player_id():
    highest_id = 0
    for player_id in players:
        if player_id.isdigit():
            highest_id = max(highest_id, int(player_id))

    return str(highest_id + 1)

#Add player option
def add_player():
    print("\n--- ADD PLAYER ---")
    name = input("Enter player name: ").strip()

    if name == "":
        print("Player name cannot be empty.")
        return

    player_id = generate_player_id()
    players[player_id] = Player(player_id, name)
    save_players()

    print(name + " was added successfully.")
    print("Player ID:", player_id)

#View players option
def view_players():
    print("\n--- PLAYERS ---")

    if not players:
        print("No players have been added.")
        return

    for player_id, player in players.items():
        print("\nPlayer ID:", player_id)
        print("Name:", player.name)
        print("Kill Teams:")

        if player.teams:
            for team in player.teams:
                print("- " + team)
        else:
            print("- No Kill Teams registered")

#Add owned kill team to player
def add_team():
    print("\n--- ADD KILL TEAM ---")

    if not players:
        print("No players available.")
        return

    view_players()
    player_id = input("\nEnter player ID: ").strip()

    if player_id not in players:
        print("Player not found.")
        return

    player = players[player_id]
    team = input("Enter Kill Team name: ").strip()

    if team == "":
        print("Kill Team name cannot be empty.")
        return

    for existing_team in player.teams:
        if existing_team.lower() == team.lower():
            print("This player already has that Kill Team.")
            return

    player.add_team(team)
    save_players()
    print(team + " was added to " + player.name + "'s roster.")

#Record match function
def record_match():
    print("\n--- RECORD MATCH ---")

    if len(players) < 2:
        print("You need at least two players.")
        return

    view_players()
    participants = []

    try:
        number_of_players = int(input("\nHow many players? (2-4): "))
        if number_of_players < 2 or number_of_players > 4:
            print("A match must have between 2 and 4 players.")
            return

    except ValueError:
        print("Please enter a valid number.")
        return

    for i in range(number_of_players):
        player_id = input("\nEnter player ID: ").strip()
        if player_id not in players:
            print("Player not found.")
            return

        if player_id in [p["player_id"] for p in participants]:
            print("A player cannot participate twice.")
            return

        player = players[player_id]

        if not player.teams:
            print(player.name + " has no registered Kill Teams.")
            print("Add a Kill Team before recording a match.")
            return

        print("\n" + player.name + "'s Kill Teams:")

        for team_number, team in enumerate(player.teams):
            print(str(team_number + 1) + ". " + team)

        try:
            team_choice = int(input("Select Kill Team: "))
            if team_choice < 1 or team_choice > len(player.teams):
                print("Invalid Kill Team selection.")
                return

        except ValueError:
            print("Please enter a valid number.")
            return

        selected_team = player.teams[team_choice - 1]

        participants.append({
            "player_id": player_id,
            "team": selected_team
        })

    print("\n--- SELECT WINNER ---")

    for i, participant in enumerate(participants):
        player = players[participant["player_id"]]
        print(str(i + 1) + ". " + player.name)

    try:
        winner_number = int(input("Who won? "))

        if winner_number < 1 or winner_number > number_of_players:
            print("Invalid winner selection.")
            return

    except ValueError:
        print("Please enter a valid number.")
        return

    winner_id = participants[winner_number - 1]["player_id"]

    existing_ids = [
        int(match["match_id"])
        for match in matches
        if match["match_id"].isdigit()
    ]

    match_id = str(max(existing_ids, default=0) + 1)
    match_date = str(date.today())

    for participant in participants:

        if participant["player_id"] == winner_id:
            result = "Win"
        else:
            result = "Loss"

        matches.append({
            "match_id": match_id,
            "date": match_date,
            "player_id": participant["player_id"],
            "team": participant["team"],
            "result": result,
            "winner_id": winner_id
        })

    save_matches()
    update_records()
    print("\nMatch recorded successfully!")

#View player stats function
def view_statistics():
    print("\n--- PLAYER STATISTICS ---")

    if not players:
        print("No players available.")
        return

    view_players()

    player_id = input("\nEnter player ID: ").strip()

    if player_id not in players:
        print("Player not found.")
        return

    player = players[player_id]

    print("\nPlayer:", player.name)

    print("\n--- OVERALL RECORD ---")
    print("Wins:", player.wins)
    print("Losses:", player.losses)
    print("Win Rate:", round(player.get_win_rate(), 2), "%")

    print("\n--- RECORD BY KILL TEAM ---")

    for team in player.teams:
        wins = 0
        losses = 0

        for match in matches:
            if match["player_id"] == player_id and match["team"] == team:

                if match["result"] == "Win":
                    wins += 1

                elif match["result"] == "Loss":
                    losses += 1

        total = wins + losses

        if total > 0:
            win_rate = (wins / total) * 100
        else:
            win_rate = 0
        print("\n" + team)
        print("Wins:", wins)
        print("Losses:", losses)
        print("Win Rate:", round(win_rate, 2), "%")

#View match history function
def view_history():
    print("\n--- MATCH HISTORY ---")

    if not matches:
        print("No matches recorded.")
        return

    displayed_matches = set()

    for match in matches:
        match_id = match["match_id"]

        if match_id in displayed_matches:
            continue

        displayed_matches.add(match_id)
        print("\nMatch ID:", match_id)
        print("Date:", match["date"])

        for participant in matches:
            if participant["match_id"] == match_id:

                player = players.get(participant["player_id"])

                if player:
                    print(
                        player.name,
                        "-",
                        participant["team"],
                        "-",
                        participant["result"]
                    )

#Edit player name
def edit_player_name():
    view_players()

    player_id = input("\nEnter player ID: ").strip()

    if player_id not in players:
        print("Player not found.")
        return

    new_name = input("Enter new player name: ").strip()
    if new_name == "":
        print("Name cannot be empty.")
        return

    players[player_id].name = new_name
    save_players()
    print("Player name updated successfully.")

#Remove kill team
def remove_team():
    view_players()

    player_id = input("\nEnter player ID: ").strip()
    if player_id not in players:
        print("Player not found.")
        return

    player = players[player_id]
    if not player.teams:
        print("This player has no Kill Teams.")
        return

    print("\n" + player.name + "'s Kill Teams:")
    for i, team in enumerate(player.teams):
        print(str(i + 1) + ". " + team)

    try:
        choice = int(input("Select team to remove: "))
        if choice < 1 or choice > len(player.teams):
            print("Invalid selection.")
            return

    except ValueError:
        print("Please enter a number.")
        return

    team = player.teams[choice - 1]

    #Prevent removing a team used in match history (IMPORTANT!!!)
    for match in matches:
        if match["player_id"] == player_id and match["team"] == team:
            print("This Kill Team has been used in a recorded match.")
            return

    player.teams.remove(team)
    save_players()

    print(team + " was removed successfully.")

#Edit result of match
def edit_match():
    view_history()

    if not matches:
        return

    match_id = input("\nEnter Match ID to edit: ").strip()

    match_records = [
        match for match in matches
        if match["match_id"] == match_id
    ]

    if not match_records:
        print("Match not found.")
        return

    print("\nParticipants:")

    for i, match in enumerate(match_records):
        player = players.get(match["player_id"])

        if player:
            print(str(i + 1) + ". " + player.name)

    try:
        winner_number = int(input("Select the new winner: "))

        if winner_number < 1 or winner_number > len(match_records):
            print("Invalid selection.")
            return

    except ValueError:
        print("Please enter a valid number.")
        return

    winner_id = match_records[winner_number - 1]["player_id"]
    for match in match_records:
        if match["player_id"] == winner_id:
            match["result"] = "Win"
        else:
            match["result"] = "Loss"

        match["winner_id"] = winner_id

    save_matches()
    update_records()

    print("Match result updated successfully.")

#Delete match
def delete_match():
    view_history()

    if not matches:
        return

    match_id = input("\nEnter Match ID to delete: ").strip()
    match_records = [
        match for match in matches
        if match["match_id"] == match_id
    ]

    if not match_records:
        print("Match not found.")
        return

    confirm = input("Are you sure you want to delete this match? (yes/no): ")

    if confirm.lower() != "yes":
        print("Deletion cancelled.")
        return

    matches[:] = [
        match for match in matches
        if match["match_id"] != match_id
    ]

    save_matches()
    update_records()

    print("Match deleted successfully.")

#View contents of data files
def view_file_contents():
    print("\n--- SAVED FILES ---")
    print("1. Player Data (JSON)")
    print("2. Match History (CSV)")

    choice = input("Select a file: ")

    if choice == "1":
        filename = PLAYER_FILE

    elif choice == "2":
        filename = MATCH_FILE

    else:
        print("Invalid selection.")
        return

    try:
        with open(filename, "r") as file:
            print("\n--- FILE CONTENTS ---")
            print(file.read())

    except FileNotFoundError:
        print("File does not exist.")

    except PermissionError:
        print("Permission denied.")

    except OSError:
        print("Could not open file.")

#Menu for managing data files
def manage_data():
    while True:
        print("\n================================")
        print("          MANAGE DATA")
        print("================================")
        print("1. Edit Player Name")
        print("2. Add Kill Team to Player")
        print("3. Remove Kill Team from Player")
        print("4. Edit Match Result")
        print("5. Delete Match")
        print("6. View Saved File Contents")
        print("7. Return to Main Menu")

        choice = input("\nSelect an option: ")

        if choice == "1":
            edit_player_name()

        elif choice == "2":
            add_team() #This is the same from prev. menu, since it'll exit to this menu, it's a little easier to fix data

        elif choice == "3":
            remove_team()

        elif choice == "4":
            edit_match()

        elif choice == "5":
            delete_match()

        elif choice == "6":
            view_file_contents()

        elif choice == "7":
            break

        else:
            print("Invalid selection.")

#Show graphs using matplotlib
def show_graph():
    print("\n--- PLAYER WIN/LOSS GRAPHS ---")

    if not players:
        print("No players available.")
        return

    view_players()

    player_id = input("\nEnter player ID: ").strip()

    if player_id not in players:
        print("Player not found.")
        return

    player = players[player_id]

    #Overall record
    overall_wins = player.wins
    overall_losses = player.losses

    #Individual team records
    team_stats = {}

    for team in player.teams:
        team_stats[team] = {
            "Wins": 0,
            "Losses": 0
        }

    for match in matches:
        if match["player_id"] == player_id:
            team = match["team"]

            if team not in team_stats:
                team_stats[team] = {
                    "Wins": 0,
                    "Losses": 0
                }

            if match["result"] == "Win":
                team_stats[team]["Wins"] += 1

            elif match["result"] == "Loss":
                team_stats[team]["Losses"] += 1

    #Create two graphs
    fig, axes = plt.subplots(1, 2, figsize=(13, 6))

    #Overall graph
    axes[0].bar(
        ["Wins", "Losses"],
        [overall_wins, overall_losses],
        label="Overall Record"
    )

    axes[0].set_title("Overall Record")
    axes[0].set_ylabel("Number of Matches")
    axes[0].set_xlabel("Match Result")

    #Kill Teams graph
    teams = list(team_stats.keys())

    wins = [team_stats[team]["Wins"] for team in teams]
    losses = [team_stats[team]["Losses"] for team in teams]

    positions = list(range(len(teams)))
    width = 0.35

    axes[1].bar(
        [position - width / 2 for position in positions],
        wins,
        width,
        label="Wins"
    )

    axes[1].bar(
        [position + width / 2 for position in positions],
        losses,
        width,
        label="Losses"
    )

    axes[1].set_title("Record by Kill Team")
    axes[1].set_ylabel("Number of Matches")
    axes[1].set_xlabel("Kill Team")
    axes[1].set_xticks(positions)
    axes[1].set_xticklabels(teams, rotation=30, ha="right")
    axes[1].legend()

    fig.suptitle(player.name + "'s Kill Team Statistics")

    plt.tight_layout()
    plt.show()


#Menu
def main():
    load_data()

    while True:
        print("\n================================")
        print("       KILL TEAM TRACKER")
        print("================================")
        print("1. Add Player")
        print("2. View Players")
        print("3. Add Kill Team to Player")
        print("4. Record Match")
        print("5. View Player Statistics")
        print("6. View Match History")
        print("7. Show Win/Loss Graphs")
        print("8. Manage Data")
        print("9. Exit")

        choice = input("\nSelect an option: ")

        if choice == "1":
            add_player()

        elif choice == "2":
            view_players()

        elif choice == "3":
            add_team()

        elif choice == "4":
            record_match()

        elif choice == "5":
            view_statistics()

        elif choice == "6":
            view_history()

        elif choice == "7":
            show_graph()

        elif choice == "8":
            manage_data()

        elif choice == "9":
            print("Cowards die in shame")
            break

        else:
            print("Invalid selection. Please try again.")


if __name__ == "__main__":
    main()


