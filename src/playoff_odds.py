# V11 DO NOT ADD IN V10
from __future__ import annotations
from copy import deepcopy
from typing import TYPE_CHECKING

from src.settings import CFBGlobalSettings

if TYPE_CHECKING:
    from src.cfb import CFB


class PlayoffOdds:
    def __init__(self, cfb: CFB):
        self.base_cfb = cfb

    def run_X_simulations(self):
        print("Calculating Odds...")
        self.teams_odds = {x.name: 0 for x in self.base_cfb.get_all_teams()}
        num_of_runs = CFBGlobalSettings.numOfRunsForPlayoffOdds.value
        for run in range(num_of_runs):
            self.run_simulation(deepcopy(self.base_cfb))

        self.teams_odds = dict(sorted(self.teams_odds.items(), key=lambda x: x[1], reverse=True))

        for team_name, team_odd in self.teams_odds.items():
            odds = round(team_odd/num_of_runs*100)

            # Please improve later
            the_team = self.base_cfb.save_load_file._return_team_by_name(team_name)
            the_team.playoff_odds = (
                odds
                if odds <= 99
                else 99
            )

        input("Done Calculating!\n")
        

    def run_simulation(self, clean_cfb: CFB):
        # Figure out way to have season run until after con champs
        while clean_cfb.week <= CFBGlobalSettings.NumOfRegWeeks.value:
            clean_cfb.play_week(print_stuff=False)

            if clean_cfb.week <= CFBGlobalSettings.WeekCFBStartsRanking.value:
                clean_cfb.ap_ranker.rank_teams()
            else:
                clean_cfb.cfb_ranker.rank_teams()

        clean_cfb.conference_championships(print_stuff=False)

        clean_cfb.cfb_ranker.rank_teams()

        made_it_teams = clean_cfb.trad_12_playoff.get_cfp_12_teams()

        for team in made_it_teams: 
            self.teams_odds[team.name] += 1

