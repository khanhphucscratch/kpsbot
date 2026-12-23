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

from bs4 import BeautifulSoup
async def extract_info(session, problem_id):
    url = f"https://relia.uk/problem/{problem_id}"

    async with session.get(url) as response:
        if response.status != 200:
            print("HTTP Error:", response.status)
            if response.status == 404 or response.status == 429:
                return None
            return problem_id, "Problem doesn't exist", -2
        html = await response.text()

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

import sqlite3
async def crawl_next_problem(conn, cursor, session):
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
    result = await extract_info(session, id)
    if result is None:
        print("Cannot retrieve more problems")
        return -1
    print(id, result)
    cursor.execute("INSERT INTO problems VALUES (?, ?, ?)", result)
    conn.commit()
    return id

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
        await crawl_next_problem(conn, cursor, session)
        await asyncio.sleep(6)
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
    recommended_problems = random.sample(available_problem, k = num_problem)
    return recommended_problems

async def printall():
    #Debugging only, and for problem listing
    conn = sqlite3.connect("qojac.db")
    cursor = conn.cursor()
    cursor.execute("""SELECT * FROM problems""")
    problems = cursor.fetchall()
    with open("test.txt", "w") as f:
        for problem in problems:
            print(problem, file = f)
#asyncio.run(printall())
#problems = asyncio.run(recommend_problems_for_user(0, 10))
#for problem in problems:
#    print(problem.signature())
