"""Using what you have learnt about web scraping, 
scrape a website for data that you are interested in. 
Try to build a CSV with the scraped data."""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import cloudscraper
import lxml
import re



def get_soup(url):
    extracted_data = []
    scraper = cloudscraper.create_scraper()
    response = scraper.get(url)
    soup = BeautifulSoup(response.text, 'lxml')
    
    div_containers = soup.find_all("div", class_=re.compile("LeaderBoardCard_leaderBoardCategory"))
    ind = 0
    for div in div_containers:
        category_name = div.find("h2", class_=re.compile("LeaderBoardCard_lbcTitle")).text
        tables = div.find_all("table", class_=re.compile("LeaderBoardPlayerCard_lbpcTable"))
        for table in tables:
            rows = table.find_all("tr", class_=re.compile("LeaderBoardPlayerCard_lbpcTableRow"))
            for row in rows:
                try:
                    cells = row.find_all('td')

                    # 1. Skip rows that don't have enough data (Headers/Footers)
                    if len(cells) < 3:
                        continue

                    # 2. Extract Anchor safely
                    player_anchor = cells[1].find("a")
                    if not player_anchor:
                        continue # Skip rows with no player link

                    # 3. Extract Data
                    position = cells[0].text.strip().replace('.', '')
                    player_name = player_anchor.text.strip()
                    
                    # Check for team span safely
                    team_span = cells[1].find("span", class_=re.compile("LeaderBoardPlayerCard_lbpcTeamAbbr"))
                    team_name = team_span.text.strip() if team_span else "N/A"
                    
                    value = cells[2].text.strip()

                    extracted_data.append({
                        "category": category_name,
                        "position": position,
                        "player_name": player_name,
                        "team_name": team_name,
                        "value": value
                    })

                except Exception as e:
                    # This catches the crash, prints it, but KEEPS THE PROGRAM RUNNING
                    print(f"Skipped a bad row at the end: {e}")
                    continue

    return extracted_data

def main():
    # print(str(get_soup("https://www.nba.com/stats/"))[0:1000])
    data = get_soup("https://www.nba.com/stats/")
    df = pd.DataFrame(data)
    df.to_csv('nba_stats.csv', index=False)
    

if __name__ == "__main__":
    main()