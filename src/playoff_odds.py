from __future__ import annotations
from copy import deepcopy
from typing import TYPE_CHECKING

from src.settings import CFBGlobalSettings

if TYPE_CHECKING:
    from src.cfb import CFB
    from src.team import Team


class PlayoffOdds:
    def __init__(self, cfb: CFB):
        self.base_cfb = cfb

    def run_X_simulations(self):
        print("Calculating Odds...")
        self.teams_odds = {x.name: PlayoffStats(x) for x in self.base_cfb.get_all_teams()}
        num_of_runs = CFBGlobalSettings.numOfRunsForPlayoffOdds.value
        for _ in range(num_of_runs):
            self.run_simulation(deepcopy(self.base_cfb))

        for _, team_odd in self.teams_odds.items():
            team_odd: PlayoffStats

            odds1 = round(team_odd.playoffs_made/num_of_runs*100)
            odds2 = (
                round(team_odd.win_and_playoff/team_odd.total_wins*100)
                if team_odd.total_wins > 0
                else 0
            )
            odds3 = (
                round(team_odd.lose_and_playoff/team_odd.total_losses*100)
                if team_odd.total_losses > 0
                else 99
            )

            team_odd.team.playoff_data.playoff_odds = (
                odds1
                if odds1 <= 99
                else 99
            )
            team_odd.team.playoff_data.playoff_odds_w = (
                odds2
                if odds2 <= 99
                else 99
            )
            team_odd.team.playoff_data.playoff_odds_l = (
                odds3
                if odds3 <= 99
                else 99
            )

        input("Done Calculating!\n")
        

    def run_simulation(self, clean_cfb: CFB):
        FIRST_WEEK_PROCESSED: bool = False
        while clean_cfb.week <= CFBGlobalSettings.NumOfRegWeeks.value:
            clean_cfb.play_week(print_stuff=False)

            if not FIRST_WEEK_PROCESSED:
                all_teams = clean_cfb.get_all_teams()
                for team in all_teams:
                    if team.opponents[clean_cfb.week-2].win:
                        self.teams_odds[team.name].total_wins += 1
                        self.teams_odds[team.name].won_first_week = True
                    else:
                        self.teams_odds[team.name].total_losses += 1

                FIRST_WEEK_PROCESSED = True

            if clean_cfb.week <= CFBGlobalSettings.WeekCFBStartsRanking.value:
                clean_cfb.ap_ranker.rank_teams()
            else:
                clean_cfb.cfb_ranker.rank_teams()

        clean_cfb.conference_championships(print_stuff=False)

        clean_cfb.cfb_ranker.rank_teams()

        made_it_teams = clean_cfb.trad_12_playoff.get_cfp_12_teams()

        for team in made_it_teams: 
            self.teams_odds[team.name].playoffs_made += 1
            if self.teams_odds[team.name].won_first_week:
                self.teams_odds[team.name].win_and_playoff += 1
            else:
                self.teams_odds[team.name].lose_and_playoff += 1
            self.teams_odds[team.name].won_first_week = False


class PlayoffStats:
    def __init__(self, team: Team):
        self.team = team
    playoffs_made: int = 0
    total_wins: int = 0
    win_and_playoff: int = 0
    total_losses: int = 0
    lose_and_playoff: int = 0

    won_first_week: bool = False


    def __str__(self):
        return f"{self.team.name}: PM: {self.playoffs_made} TW: {self.total_wins} WP: {self.win_and_playoff} TL: {self.total_losses} LP: {self.lose_and_playoff}\n"
