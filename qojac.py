from dataclasses import dataclass

@dataclass
class QojacProblem:
    problemId: int
    problemName: str
    rating: int | None = None

    def __init__(self, problemId, problemName, rating):
        self.problemId = problemId
        self.problemName = problemName
        self.rating = rating
    @property

    def url(self):
        return f"https://qoj.ac/problem/{self.problemId}"

    def __str__(self):
        return f"{self.problemId}"

    def signature(self):
        return f"QOJAC - {self.problemName}"

import aiohttp
import asyncio
import time

import os, proxy_crawler
from bs4 import BeautifulSoup
proxy_list = []

async def extract_info(session, problem_id):
    global proxy_list
    while len(proxy_list) == 0:
        #Fetch new proxies
        proxy_list = await proxy_crawler.fetch_proxy()
        await asyncio.sleep(1)

    url = f"https://relia.uk/problem/{problem_id}"
    proxy = proxy_list[0]
    print(proxy)
    timeout = aiohttp.ClientTimeout(total=6)

    try:
        async with session.get(url, proxy=proxy, timeout=timeout) as response:
            html = await response.text()
            if response.status != 200:
                print("HTTP Error:", response.status)
                if response.status == 404:
                    proxy_list.pop(0)
                    return None
                if response.status == 429:
                    proxy_list.pop(0)
                    return -2

                return problem_id, "Problem doesn't exist", -2

    except (aiohttp.ClientError, asyncio.TimeoutError) as e:
        proxy_list.pop(0)
        print("Request failed:", e)
        return None

    os.makedirs("qoj_html_files", exist_ok = True)
    with open(f"qoj_html_files/{problem_id}.html", "w", encoding="utf-8") as f:
        print(html, file = f)

    soup = BeautifulSoup(html, "html.parser")

    title = soup.select_one("h1.page-header")
    bar = soup.select_one("div.progress-bar")

    if title is None:
        return None
    name = title.get_text(strip=True)

    if bar is not None and bar.has_attr("aria-valuenow"):
        difficulty = int(bar["aria-valuenow"])
    else:
        difficulty = -1
    return problem_id, name, difficulty

async def testing():
    headers = {
        "User-Agent": "Mozilla/5.0"
    }
    async with aiohttp.ClientSession(headers=headers) as session:
        await extract_info(session=session, problem_id=1)
import sqlite3
async def crawl_next_problem(conn, cursor, session, problem_list):
    #Create the table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS problems (
        problem_id INTEGER PRIMARY KEY,
        problem_name TEXT,
        rating INTEGER
    )
    """)

    conn.commit()
    #Fetch problems
    cursor.execute("""
        SELECT MAX(problem_id) FROM problems
    """)
    id = (cursor.fetchone()[0] or 0) + 1
    print(id-1, "problems already found in the database")
    print("Crawling more problems")
    if id in problem_list:
        result = await extract_info(session, id)
    else:
        result = (id, "Problem doesn't exist", -2)
    if result is None or result == -2:
        print("Cannot retrieve more problems")
        if result is None:
            return -1
        else:
            return -2
    print(id, result)
    cursor.execute("INSERT INTO problems VALUES (?, ?, ?)", result)
    conn.commit()
    return id


async def fetch_one_page(page_id):
    #open("problem_list.txt", "w").close()
    global proxy_list
    num_problem = 0
    ok = 0
    while ok == 0:
        while len(proxy_list) == 0:
            #Fetch new proxies
            proxy_list = await proxy_crawler.fetch_proxy()
            await asyncio.sleep(1)

        url = f"https://relia.uk/problems?page={page_id}"
        proxy = proxy_list[0]
        print(proxy)
        timeout = aiohttp.ClientTimeout(total=6)

        headers = {
            "User-Agent": "Mozilla/5.0"
        }
        try:
            async with aiohttp.ClientSession(headers = headers) as session:
                async with session.get(url, proxy = proxy, timeout = timeout) as response:
                    html = await response.text()
        except (aiohttp.ClientError, asyncio.TimeoutError) as e:
            proxy_list.pop(0)
            continue

        soup = BeautifulSoup(html, "html.parser")
        tables = soup.find_all("table")
        if len(tables) == 0:
            proxy_list.pop(0)
            continue
        table = tables[0]
        rows = table.find_all("tr")
        for row in rows:
            cells = row.find_all(["td", "th"])
            val = cells[0].text.strip()
            if not val or val[0] != '#':
                continue
            num_problem += 1
            with open("problem_list.txt", "a") as f:
                print(val[1 : len(val)], file = f)
        ok = 1    
    return num_problem 

#open("problem_list.txt", "w").close()
#result = asyncio.run(fetch_one_page(31))
#print(result)

async def main():
    #As a template only
    #Create and connect to the DB
    conn = sqlite3.connect("qojac.db")
    cursor = conn.cursor()
    #Create session
    headers = {
        "User-Agent": "Mozilla/5.0"
    }
    async with aiohttp.ClientSession(headers=headers) as session:
        result = await crawl_next_problem(conn, cursor, session)
        if result >= 0:
            await asyncio.sleep(2)
    conn.commit()
    conn.close()

import random
async def recommend_problems_for_user(min_rating, max_rating, solved_problem = [], num_problem = 1):
    conn = sqlite3.connect("qojac.db")
    cursor = conn.cursor()

    cursor.execute(f"""
    SELECT problem_id, problem_name, rating
    FROM problems
    WHERE rating >= {min_rating}
    AND rating <= {max_rating}
    """)

    problems = cursor.fetchall()

    available_problem = []
    for problem in problems:
        cur = QojacProblem(*problem)
        if cur.signature() in solved_problem:
            continue
        available_problem.append(cur)

    if len(available_problem) < num_problem:
        return available_problem
    recommended_problems = random.sample(available_problem, k = num_problem)
    return recommended_problems

async def printall():
    #Debugging only, and for problem listing
    conn = sqlite3.connect("qojac.db")
    cursor = conn.cursor()
    cursor.execute("""SELECT * FROM problems""")
    problems = cursor.fetchall()
    with open("test.txt", "w", encoding="utf-8") as f:
        for problem in problems:
            print(problem, file = f)

#asyncio.run(testing())
#asyncio.run(printall())
#problems = asyncio.run(recommend_problems_for_user(0, 10))
#for problem in problems:
#    print(problem.signature())