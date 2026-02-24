import cloudscraper
from bs4 import BeautifulSoup
import psycopg2
from datetime import datetime
from enum import Enum


class NBATeam(Enum):
    ATL = "Atlanta Hawks"
    BOS = "Boston Celtics"
    BRK = "Brooklyn Nets"
    CHO = "Charlotte Hornets"
    CHI = "Chicago Bulls"
    CLE = "Cleveland Cavaliers"
    DAL = "Dallas Mavericks"
    DEN = "Denver Nuggets"
    DET = "Detroit Pistons"
    GSW = "Golden State Warriors"
    HOU = "Houston Rockets"
    IND = "Indiana Pacers"
    LAC = "Los Angeles Clippers"
    LAL = "Los Angeles Lakers"
    MEM = "Memphis Grizzlies"
    MIA = "Miami Heat"
    MIL = "Milwaukee Bucks"
    MIN = "Minnesota Timberwolves"
    NOP = "New Orleans Pelicans"
    NYK = "New York Knicks"
    OKC = "Oklahoma City Thunder"
    ORL = "Orlando Magic"
    PHI = "Philadelphia 76ers"
    PHO = "Phoenix Suns"
    POR = "Portland Trail Blazers"
    SAC = "Sacramento Kings"
    SAS = "San Antonio Spurs"
    TOR = "Toronto Raptors"
    UTA = "Utah Jazz"
    WAS = "Washington Wizards"

for team in NBATeam:
    print(team)
    
    scraper = cloudscraper.create_scraper()
    URL = f"https://www.basketball-reference.com/teams/{team.name}/2026.html"

    page = scraper.get(URL)
    soup = BeautifulSoup(page.content, "html.parser")

    roster_table = soup.find("table", id="roster")

    if roster_table:
        # Connect to Postgres
        conn = psycopg2.connect(
            host="localhost",
            port=5433,
            database="postgres",
            user="postgres",
            password="Weetree12!"
        )
        cur = conn.cursor()
        
        rows = roster_table.find("tbody").find_all("tr")
        
        for row in rows:
            # Extract data
            number_elem = row.find("th")
            number = number_elem.get_text(strip=True) if number_elem else None
            number = int(number) if number and number.isdigit() else None
            
            player_elem = row.find("td", {"data-stat": "player"})
            player = player_elem.get_text(strip=True).split("(")[0].strip() if player_elem else None
            
            position = row.find("td", {"data-stat": "pos"}).get_text(strip=True)
            height = row.find("td", {"data-stat": "height"}).get_text(strip=True)
            
            weight_elem = row.find("td", {"data-stat": "weight"})
            weight = weight_elem.get_text(strip=True) if weight_elem else None
            weight = int(weight) if weight and weight.isdigit() else None
            
            birth_date_elem = row.find("td", {"data-stat": "birth_date"})
            birth_date_str = birth_date_elem.get_text(strip=True) if birth_date_elem else None
            birth_date = datetime.strptime(birth_date_str, "%B %d, %Y").date() if birth_date_str else None
            
            birth_country_elem = row.find("td", {"data-stat": "flag"})
            birth_country = birth_country_elem.get_text(strip=True).split()[-1] if birth_country_elem else None
            
            years_exp = row.find("td", {"data-stat": "years_experience"}).get_text(strip=True)
            
            college_elem = row.find("td", {"data-stat": "college"})
            college = college_elem.get_text(strip=True) if college_elem else None
            
            # Insert into database
            insert_query = '''
                INSERT INTO "bballRefData"."NBA_ROSTERS" 
                ("TEAM", "NUMBER", "PLAYER", "POSITION", "HEIGHT", "WEIGHT", 
                "BIRTH_DAY", "BIRTH_COUNTRY", "YEARS_EXP", "COLLEGE")
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT ("PLAYER") DO UPDATE SET
                    "TEAM" = EXCLUDED."TEAM",
                    "NUMBER" = EXCLUDED."NUMBER",
                    "POSITION" = EXCLUDED."POSITION",
                    "HEIGHT" = EXCLUDED."HEIGHT",
                    "WEIGHT" = EXCLUDED."WEIGHT",
                    "BIRTH_DAY" = EXCLUDED."BIRTH_DAY",
                    "BIRTH_COUNTRY" = EXCLUDED."BIRTH_COUNTRY",
                    "YEARS_EXP" = EXCLUDED."YEARS_EXP",
                    "COLLEGE" = EXCLUDED."COLLEGE"
            '''
            
            cur.execute(insert_query, (
                team.value, number, player, position, height, weight,
                birth_date, birth_country, years_exp, college
            ))
        
        conn.commit()
        cur.close()
        conn.close()
        
        print(f"✓ Successfully inserted {len(rows)} players into the database")
    else:
        print("Roster table not found")