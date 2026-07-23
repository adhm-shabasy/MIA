import random
from enum import Enum

class Position(Enum):
    FORWARD = 1
    MIDFIELDER = 2
    DEFENDER = 3
    GOALKEEPER = 4

ATTACKING_POSITIONS = (Position.FORWARD, Position.MIDFIELDER)
DEFENDING_POSITIONS = (Position.DEFENDER, Position.GOALKEEPER)

class EventType(Enum):
    GOAL = 1
    SUBSTITUTION = 2
    HALF_TIME = 3
    FULL_TIME = 4

class Phase(Enum):
    REGULATION = 1
    FINISHED = 2

class Player:
    def __init__(self, name, position, base_attack, base_defense):
        self.name = name
        self.position = position
        self.base_attack = base_attack
        self.base_defense = base_defense
        self.stamina = 100.0

    def deplete_stamina(self, rate):
        if self.stamina > 10.0:
            self.stamina -= rate
        if self.stamina < 10.0:
            self.stamina = 10.0

    def get_effective_attack(self):
        return self.base_attack * (self.stamina / 100.0)

    def get_effective_defense(self):
        return self.base_defense * (self.stamina / 100.0)

    def __repr__(self):
        return f"{self.name}({self.position.name})"

class Team:
    def __init__(self, country_name, roster, active_lineup):
        self.country_name = country_name
        self.roster = roster                
        self.active_lineup = active_lineup  
        self.substitutions_remaining = 5

    def get_bench(self):
        return [p for p in self.roster if p not in self.active_lineup]

    def get_aggregate_attack(self):
        attackers = [p for p in self.active_lineup if p.position in ATTACKING_POSITIONS]
        total = sum(p.get_effective_attack() for p in attackers)
        return total / len(attackers)

    def get_aggregate_defense(self):
        defenders = [p for p in self.active_lineup if p.position in DEFENDING_POSITIONS]
        total = sum(p.get_effective_defense() for p in defenders)
        return total / len(defenders)

    def execute_substitution(self, player_out, player_in):
        if self.substitutions_remaining <= 0:
            return False
        if player_out not in self.active_lineup:
            return False
        if player_in not in self.get_bench():
            return False

        index = self.active_lineup.index(player_out)
        self.active_lineup[index] = player_in
        self.substitutions_remaining -= 1
        return True

class MatchEvent:

    def __init__(self, event_id, event_type, minute, team, player, outcome_text):
        self.event_id = event_id
        self.event_type = event_type
        self.minute = minute
        self.team = team
        self.player = player
        self.outcome_text = outcome_text

    def to_string(self):
        team_name = self.team.country_name if self.team else "N/A"
        player_name = self.player.name if self.player else ""
        return f"[{self.minute:>2}'] {self.event_type.name:<12} {team_name:<15} {player_name} {self.outcome_text}"

class Match:

    def __init__(self, home_team, away_team):
        self.home_team = home_team
        self.away_team = away_team
        self.home_score = 0
        self.away_score = 0
        self.current_minute = 0
        self.timeline = []
        self.phase = Phase.REGULATION
        self._event_counter = 0

    def _next_event_id(self):
        self._event_counter += 1
        return f"EVT{self._event_counter:04d}"

    def run_minute_tick(self):
        self.current_minute += 1

        for player in self.home_team.active_lineup:
            player.deplete_stamina(0.5)
        for player in self.away_team.active_lineup:
            player.deplete_stamina(0.5)

        self.process_goal_attempt(self.home_team, self.away_team)
        self.process_goal_attempt(self.away_team, self.home_team)

    def process_goal_attempt(self, attacking_team, defending_team):
        if random.random() >= 0.10:
            return  # no attempt generated this minute

        attack_rating = attacking_team.get_aggregate_attack() * random.uniform(0.75, 1.25)
        defense_rating = defending_team.get_aggregate_defense() * 1.3 * random.uniform(0.80, 1.20)

        if attack_rating > defense_rating:
            if attacking_team is self.home_team:
                self.home_score += 1
            else:
                self.away_score += 1

            attackers = [p for p in attacking_team.active_lineup if p.position in ATTACKING_POSITIONS]
            scorer = random.choice(attackers)

            event = MatchEvent(
                event_id=self._next_event_id(),
                event_type=EventType.GOAL,
                minute=self.current_minute,
                team=attacking_team,
                player=scorer,
                outcome_text="scores!",
            )
            self.timeline.append(event)

    def simulate(self):
        for _ in range(45):
            self.run_minute_tick()

        self.timeline.append(MatchEvent(
            self._next_event_id(), EventType.HALF_TIME, self.current_minute,
            None, None, "Half-time"
        ))

        for _ in range(45):
            self.run_minute_tick()

        self.phase = Phase.FINISHED
        self.timeline.append(MatchEvent(
            self._next_event_id(), EventType.FULL_TIME, self.current_minute,
            None, None, "Full-time"
        ))

        return self._determine_result()

    def _determine_result(self):
        if self.home_score > self.away_score:
            return f"{self.home_team.country_name} WIN"
        elif self.away_score > self.home_score:
            return f"{self.away_team.country_name} WIN"
        else:
            return "DRAW"

def build_squad(country_name):
    roster = []

    kit_numbers = random.sample(range(1, 100), 26)  
    next_kit = iter(kit_numbers)

    for i in range(3):
        roster.append(Player(f"Player {next(next_kit)}", Position.GOALKEEPER,
                              random.randint(20, 40), random.randint(55, 75)))
    for i in range(8):
        roster.append(Player(f"Player {next(next_kit)}", Position.DEFENDER,
                              random.randint(30, 60), random.randint(55, 75)))
    for i in range(8):
        roster.append(Player(f"Player {next(next_kit)}", Position.MIDFIELDER,
                              random.randint(60, 90), random.randint(40, 70)))
    for i in range(7):
        roster.append(Player(f"Player {next(next_kit)}", Position.FORWARD,
                              random.randint(70, 95), random.randint(20, 50)))

    active_lineup = (
        roster[0:1]      # 1 goalkeeper
        + roster[3:7]    # 4 defenders
        + roster[11:15]  # 4 midfielders
        + roster[19:22]  # 3 forwards
    )

    return Team(country_name, roster, active_lineup)

def main():
    home = build_squad("TEAM_1")
    away = build_squad("TEAM_2")

    match = Match(home, away)
    result = match.simulate()

    print(f"Final Score: {home.country_name} {match.home_score} - {match.away_score} {away.country_name}")
    print(f"Result: {result}")
    print()
    print("=== Match Timeline ===")
    for event in match.timeline:
        print(event.to_string())


if __name__ == "__main__":
    main()