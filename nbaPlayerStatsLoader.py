import cloudscraper
from bs4 import BeautifulSoup
import psycopg2
import time

scraper = cloudscraper.create_scraper()

# Connect to Postgres
conn = psycopg2.connect(
    host="localhost",
    port=5433,
    database="postgres",
    user="postgres",
    password="Weetree12!"
)
cur = conn.cursor()

active_players = []

for letter in 'abcdefghijklmnopqrstuvwxyz':
    URL = f"https://www.basketball-reference.com/players/{letter}/"
    page = scraper.get(URL)
    soup = BeautifulSoup(page.content, "html.parser")
    
    print(f"Scraping players starting with '{letter.upper()}'...")
    print(f"Status code: {page.status_code}")  # Add this
    
    player_rows = soup.find_all("th", {"data-stat": "player"})
    print(f"Found {len(player_rows)} player rows")  # Add this
    
    for row in player_rows:
        strong_tag = row.find("strong")
        if strong_tag:
            print(f"  Active: {strong_tag.get_text()}")  # Add this
            player_link = row.find("a")
            if player_link:
                player_name = player_link.get_text(strip=True)
                player_url = "https://www.basketball-reference.com" + player_link['href']
                active_players.append({
                    "name": player_name,
                    "url": player_url
                })
    
    time.sleep(3)

print(f"\nFound {len(active_players)} active players")

def safe_int(value):
    try:
        return int(value) if value and value.strip() else None
    except:
        return None

def safe_float(value):
    try:
        return float(value) if value and value.strip() else None
    except:
        return None
    
for i, player in enumerate(active_players):
    print(f"[{i+1}/{len(active_players)}] Scraping {player['name']}...")
    
    try:
        page = scraper.get(player['url'])
        soup = BeautifulSoup(page.content, "html.parser")
        
        totals_table = soup.find("table", id="totals_stats")
        
        if totals_table:
            rows = totals_table.find("tbody").find_all("tr")
            
            for row in rows:
                # Skip header rows that appear in the middle of tables
                if row.get("class") and "thead" in row.get("class"):
                    continue
                
                season = row.find("th", {"data-stat": "season"})
                if not season:
                    continue
                    
                season_text = season.get_text(strip=True)
                
                # Extract all stats
                age = safe_int(row.find("td", {"data-stat": "age"}).get_text(strip=True) if row.find("td", {"data-stat": "age"}) else None)
                team = row.find("td", {"data-stat": "team_id"}).get_text(strip=True) if row.find("td", {"data-stat": "team_id"}) else None
                position = row.find("td", {"data-stat": "pos"}).get_text(strip=True) if row.find("td", {"data-stat": "pos"}) else None
                games_played = safe_int(row.find("td", {"data-stat": "g"}).get_text(strip=True) if row.find("td", {"data-stat": "g"}) else None)
                games_started = safe_int(row.find("td", {"data-stat": "gs"}).get_text(strip=True) if row.find("td", {"data-stat": "gs"}) else None)
                minutes_played = safe_int(row.find("td", {"data-stat": "mp"}).get_text(strip=True) if row.find("td", {"data-stat": "mp"}) else None)
                fg = safe_int(row.find("td", {"data-stat": "fg"}).get_text(strip=True) if row.find("td", {"data-stat": "fg"}) else None)
                fga = safe_int(row.find("td", {"data-stat": "fga"}).get_text(strip=True) if row.find("td", {"data-stat": "fga"}) else None)
                fg_pct = safe_float(row.find("td", {"data-stat": "fg_pct"}).get_text(strip=True) if row.find("td", {"data-stat": "fg_pct"}) else None)
                fg3 = safe_int(row.find("td", {"data-stat": "fg3"}).get_text(strip=True) if row.find("td", {"data-stat": "fg3"}) else None)
                fg3a = safe_int(row.find("td", {"data-stat": "fg3a"}).get_text(strip=True) if row.find("td", {"data-stat": "fg3a"}) else None)
                fg3_pct = safe_float(row.find("td", {"data-stat": "fg3_pct"}).get_text(strip=True) if row.find("td", {"data-stat": "fg3_pct"}) else None)
                fg2 = safe_int(row.find("td", {"data-stat": "fg2"}).get_text(strip=True) if row.find("td", {"data-stat": "fg2"}) else None)
                fg2a = safe_int(row.find("td", {"data-stat": "fg2a"}).get_text(strip=True) if row.find("td", {"data-stat": "fg2a"}) else None)
                efg_pct = safe_float(row.find("td", {"data-stat": "efg_pct"}).get_text(strip=True) if row.find("td", {"data-stat": "efg_pct"}) else None)
                ft = safe_int(row.find("td", {"data-stat": "ft"}).get_text(strip=True) if row.find("td", {"data-stat": "ft"}) else None)
                fta = safe_int(row.find("td", {"data-stat": "fta"}).get_text(strip=True) if row.find("td", {"data-stat": "fta"}) else None)
                ft_pct = safe_float(row.find("td", {"data-stat": "ft_pct"}).get_text(strip=True) if row.find("td", {"data-stat": "ft_pct"}) else None)
                orb = safe_int(row.find("td", {"data-stat": "orb"}).get_text(strip=True) if row.find("td", {"data-stat": "orb"}) else None)
                drb = safe_int(row.find("td", {"data-stat": "drb"}).get_text(strip=True) if row.find("td", {"data-stat": "drb"}) else None)
                trb = safe_int(row.find("td", {"data-stat": "trb"}).get_text(strip=True) if row.find("td", {"data-stat": "trb"}) else None)
                ast = safe_int(row.find("td", {"data-stat": "ast"}).get_text(strip=True) if row.find("td", {"data-stat": "ast"}) else None)
                stl = safe_int(row.find("td", {"data-stat": "stl"}).get_text(strip=True) if row.find("td", {"data-stat": "stl"}) else None)
                blk = safe_int(row.find("td", {"data-stat": "blk"}).get_text(strip=True) if row.find("td", {"data-stat": "blk"}) else None)
                tov = safe_int(row.find("td", {"data-stat": "tov"}).get_text(strip=True) if row.find("td", {"data-stat": "tov"}) else None)
                pf = safe_int(row.find("td", {"data-stat": "pf"}).get_text(strip=True) if row.find("td", {"data-stat": "pf"}) else None)
                pts = safe_int(row.find("td", {"data-stat": "pts"}).get_text(strip=True) if row.find("td", {"data-stat": "pts"}) else None)
                
                # Triple doubles and awards might not exist in totals table
                triple_doubles = None
                awards = None
                
                # Insert into database
                insert_query = '''
                    INSERT INTO "bballRefData"."ACTIVE_PLAYER_CAREER_STATS" 
                    ("PLAYER_NAME", "AGE", "TEAM", "POSITION", "SEASON", "GAMES_PLAYED", 
                     "GAMES_STARTED", "MINUTES_PLAYED", "FIELD_GOALS_MADE", "FIELD_GOALS_ATTEMPTED",
                     "FIELD_GOAL_PERCENTAGE", "THREES_MADE", "THREES_ATTEMPTED", "THREE_PT_PERCENTAGE",
                     "TWO_PTRS_MADE", "TWO_PTRS_ATTEMPTED", "EFF_FG_PERCENTAGE", "FT_MADE",
                     "FT_ATTEMPTED", "FT_PERCENTAGE", "OFF_RBNDS", "DEF_RBNDS", "TOTAL_RBNDS",
                     "ASSISTS", "STEALS", "BLOCKS", "TURNOVERS", "PERSONAL_FOULS", "POINTS",
                     "TRIPLE_DOUBLES", "AWARDS")
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT ("PLAYER_NAME") DO NOTHING
                '''
                
                cur.execute(insert_query, (
                    player['name'], age, team, position, season_text, games_played,
                    games_started, minutes_played, fg, fga, fg_pct, fg3, fg3a, fg3_pct,
                    fg2, fg2a, efg_pct, ft, fta, ft_pct, orb, drb, trb, ast, stl, blk,
                    tov, pf, pts, triple_doubles, awards
                ))
            
            conn.commit()
            print(f"✓ Inserted stats for {player['name']}")
        else:
            print(f"✗ No totals table for {player['name']}")
    
    except Exception as e:
        print(f"✗ Error scraping {player['name']}: {e}")
        conn.rollback()
    
    time.sleep(2)  # Be nice to the server

cur.close()
conn.close()

print(f"\n✓ Completed scraping {len(active_players)} active players")