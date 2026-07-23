teams = ["ARG", "MEX", "POL", "KSA"]

matches = [("ARG", "MEX"), ("ARG", "POL"), ("ARG", "KSA"), ("MEX", "POL"), ("MEX", "KSA"), ("POL", "KSA")]

def build_standings(teams):
    standings = {}
    for team in teams:
        standings[team] = {"P": 0, "W": 0, "D": 0, "L": 0, "GF": 0, "GA": 0, "GD": 0, "Pts": 0}
    return standings

def process_match(standings, t1, t2, g1, g2):
    s1 = standings[t1]
    s2 = standings[t2]

    s1["P"] += 1
    s2["P"] += 1
    
    s1["GF"] += g1
    s2["GF"] += g2
    s1["GA"] += g2
    
    s2["GA"] += g1
    s1["GD"] = s1["GF"] - s1["GA"]
    s2["GD"] = s2["GF"] - s2["GA"]

    if g1 > g2:
        s1["W"] += 1
        s1["Pts"] += 3
        s2["L"] += 1
    elif g2 > g1:
        s2["W"] += 1
        s2["Pts"] += 3
        s1["L"] += 1
    else:
        s1["D"] += 1
        s1["Pts"] += 1
        s2["D"] += 1
        s2["Pts"] += 1

def score(t1, t2):
    while True:
        scores = input(f"{t1} vs {t2} (format 2-0): ").strip()
        goals = scores.split("-")
        if len(goals) == 2 and goals[0].lstrip("-").isdigit() and goals[1].lstrip("-").isdigit():
            g1 = int(goals[0])
            g2 = int(goals[1])
            if g1 >= 0 and g2 >= 0:
                return g1, g2
        print("invalid input")

def formatting(gd):
    if gd > 0:
        return f"+{gd}"
    else:
        return f"{gd}"

def print_standings(standings):
    ordered = sorted(standings.keys(), key=lambda t: (-standings[t]["Pts"], -standings[t]["GD"], -standings[t]["GF"]))
    header = f"{'Team':<5}{'P':>3}{'W':>3}{'D':>3}{'L':>3}{'GF':>5}{'GA':>5}{'GD':>5}{'Pts':>5}"
    print(header)
    for team in ordered:
        s = standings[team]
        gd_str = formatting(s["GD"])
        print(f"{team:<5}{s['P']:>3}{s['W']:>3}{s['D']:>3}{s['L']:>3}{s['GF']:>5}{s['GA']:>5}{gd_str:>5}{s['Pts']:>5}")

def main():
    standing = build_standings(teams)

    for t1, t2 in matches:
        g1, g2 = score(t1, t2)
        process_match(standing, t1, t2, g1, g2)

    print_standings(standing)

if __name__ == "__main__":
    main()