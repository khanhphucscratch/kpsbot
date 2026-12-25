import aiohttp, asyncio
from bs4 import BeautifulSoup
import random
async def fetch_proxy():
    url = f"https://www.freeproxy.world/?type=http&anonymity=&country=&speed=&port=&page={random.randint(1, 500)}"
    headers = {
        "User-Agent": "Mozilla/5.0"
    }
    async with aiohttp.ClientSession(headers=headers) as session:
        async with session.get(url) as response:
            html = await(response.text())

    with open("test.txt", "w") as f:
        print(html, file = f)

    #Find proxy
    soup = BeautifulSoup(html, "html.parser")
    tables = soup.find_all("table")
    if len(tables) == 0:
        return []
    table = tables[0]
    rows = table.find_all("tr")
    proxies = []
    for row in rows:
        cells = row.find_all(["td", "th"])
        link = cells[0].text.strip()
        port = cells[1].text.strip()
        proxies.append(f"http://{link}:{port}")
    return proxies

#result = asyncio.run(fetch_proxy())
#for i in result:
#    print(i)