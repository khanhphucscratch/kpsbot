import os
import discord
from discord import app_commands
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

class MyBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(intents=intents)

        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()

bot = MyBot()

#____________________________________This part is for Codeforces________________________
codeforces_account = {}
codeforces_verifying_account = {}
existed_account = set()
validating_account = {}
current_training_status = {}

@bot.tree.command(
    name="hello",
    description="Say hello to someone!"
)
async def say_hello(interaction: discord.Interaction, name: str):
    await interaction.response.send_message("Hello " + name)

import json

#Account manager
expired_time = 300
import asyncio
account_lock = asyncio.Lock()
import time
import codeforces
@bot.tree.command(
    name="add_handle",
    description="Add a Codeforces handle"
)
async def add_handle(interaction: discord.Interaction, handle: str):
    async with account_lock:
        await interaction.response.defer()
        user_id = interaction.user.id
        if user_id not in codeforces_account:
            codeforces_account[user_id] = set()
        if len(codeforces_account[user_id]) >= 3:
            await interaction.followup.send("No more than 3 accounts for each user")
            return
        curtime = time.time()
        if codeforces_verifying_account.get(user_id) is not None:
            ltime = codeforces_verifying_account[user_id][1]
            last_handle = codeforces_verifying_account[user_id][0]
            codeforces_verifying_account.pop(user_id, None)
            if validating_account.get(last_handle) == ltime:
                validating_account.pop(last_handle, None)
            if curtime > ltime + expired_time:
                await interaction.followup.send("Last verification expired, verifying new account")
            else:
                await interaction.followup.send("Be careful. You are verifying another account. This with nullify that process")
        if handle in existed_account:
            await interaction.followup.send("Registered handle, please choose another handle")
            return
        if handle in validating_account and validating_account.get(handle) + expired_time > curtime:
            await interaction.followup.send("This handle is being validated by someone else")
            return

        codeforces_verifying_account[user_id] = (handle, curtime)
        validating_account[handle] = curtime
        msg = f"{handle}, you have 5 minutes to submit a compile error to this problem: https://codeforces.com/problemset/problem/4/A \nAfter that, use /handle_verify to complete verifying your handle"
        await interaction.followup.send(msg)

@bot.tree.command(
    name="verify_handle",
    description="Verify a Codeforces handle"
)
async def verify_handle(interaction: discord.Interaction):
    async with account_lock:
        await interaction.response.defer()

        user = interaction.user
        user_id = interaction.user.id
        if codeforces_verifying_account.get(user_id) is None:
            await interaction.followup.send("You are verifying no handle. Use /add_handle first")
            return
        handle, ltime = codeforces_verifying_account[user_id]
        if time.time() > ltime + expired_time:
            codeforces_verifying_account.pop(user_id, None)
            if validating_account.get(handle) == ltime:
                validating_account.pop(handle, None)
            await interaction.followup.send("Verification expired")
            return
        result = await codeforces.verifying_account(handle, ltime, ltime + expired_time)
        if result == False:
            await interaction.followup.send("Find no submission to verify " + handle)
            return

        if user_id not in codeforces_account:
            codeforces_account[user_id] = set()
        codeforces_account[user_id].add(handle)
        codeforces_verifying_account[user_id] = None
        existed_account.add(handle)
        validating_account.pop(handle, None)

        msg = "Sucessfully added handle " + handle + " to " + str(user)
        await interaction.followup.send(msg)


@bot.tree.command(
    name="delete_handle",
    description="Delete current handle"
)
async def delete_handle(interaction: discord.Interaction, handle: str):
    user = interaction.user
    user_id = interaction.user.id
    if user_id not in codeforces_account:
        await interaction.response.send_message("Find no such registered handle")
        return
    if handle not in codeforces_account[user_id]:
        await interaction.response.send_message("Find no such registered handle")
        return
    codeforces_account[user_id].discard(handle)
    existed_account.discard(handle)
    await interaction.response.send_message("Clear handle for user " + str(user))


@bot.tree.command(
    name="show_handle_list",
    description="See all current handle"
)
async def show_handle_list(interaction: discord.Interaction):
    user = interaction.user
    user_id = interaction.user.id
    if user_id not in codeforces_account:
        codeforces_account[user_id] = set()

    msg = ""
    for handle in codeforces_account[user_id]:
        msg += handle + " "
    await interaction.response.send_message("All handle of user " + str(user) + ": " + msg)

#Actually recommend problem
from dataclasses import dataclass
from typing import Any
@dataclass
class Problem:
    oj: str
    problem: Any



@bot.tree.command(
    name = "train_getproblem",
    description="Recommend a problem"
)
async def train_getproblem(interaction: discord.Interaction, min_rating: int, max_rating: int, hide_rating: bool = False, minimum_id: int = 0):
    await interaction.response.defer()
    user_id = interaction.user.id
    user = interaction.user
    if current_training_status.get(user_id) is not None:
        await interaction.followup.send("You are training on a problem. Keep training, or use train_giveup / train_completed")
        return

    if codeforces_account.get(user_id) is None:
        codeforces_account[user_id] = set()
    handle_list = codeforces_account[user_id]
    recommended_problem = await codeforces.recommend_problems_for_user(handle_list, min_rating = min_rating, max_rating = max_rating, minimum_id = minimum_id)
    if len(recommended_problem) == 0:
        await interaction.followup.send("Found no problem")
        return

    chosen_problem = recommended_problem[0]
    current_training_status[user_id] = Problem(oj = "codeforces", problem = chosen_problem)

    await interaction.followup.send(f"{str(user)}, Found a problem for you! \nProblem link: {chosen_problem.url}, rating = {chosen_problem.rating if hide_rating == False else '?'}")
    return
@bot.tree.command(
    name = "train_giveup",
    description="Giveup your current problem"
)

#This should also work with atcoder
async def train_giveup(interaction: discord.Interaction):
    await interaction.response.defer()
    user_id = interaction.user.id
    if current_training_status.get(user_id) is None:
        await interaction.followup.send("Find no ongoing problem")
        return

    problem = current_training_status[user_id].problem
    msg = f"Give up on problem {str(problem)} \nrating: {problem.rating}" 
    current_training_status[user_id] = None
    await interaction.followup.send(msg)
    return

#This is modified to work with Atcoder problems and QOJ problems
oj_solved_problem = {}
@bot.tree.command(
    name = "train_completed",
    description="Completed your current problem"
)
async def train_completed(interaction: discord.Interaction):
    await interaction.response.defer()
    user = interaction.user
    user_id = interaction.user.id
    if current_training_status.get(user_id) is None:
        await interaction.followup.send("Find no ongoing problem")
        return

    if current_training_status[user_id].oj == "codeforces":
        problem = current_training_status[user_id].problem
        problem_code = (problem.contestId, problem.index)
        handle_list = codeforces_account[user_id]

        result = await codeforces.check_if_accepted(handle_list, problem_code)
        if result == True:
            msg = f"{user} got Accepted on problem: {str(problem)} \nrating: {problem.rating}"
            current_training_status[user_id] = None
            await interaction.followup.send(msg)
        else:
            await interaction.followup.send("Found no Accepted submission. Continue your training!")
        return
    else:
        problem = current_training_status[user_id].problem
        if oj_solved_problem.get(user_id) is None:
            oj_solved_problem[user_id] = []
        oj_solved_problem[user_id].append(problem.signature())
        msg = f"{user} got Accepted on problem: {str(problem)} \nrating: {problem.rating}"
        current_training_status[user_id] = None
        await interaction.followup.send(msg)

@bot.tree.command(
    name = "current_problem",
    description="Your current problem"
)

#This also work with atcoder
async def current_problem(interaction: discord.Interaction):
    user = interaction.user
    user_id = interaction.user.id
    if current_training_status.get(user_id) is None:
        await interaction.response.send_message("You are not currently solving a problem")
        return

    problem = current_training_status.get(user_id)
    await interaction.response.send_message("User " + str(user) + " is solving problem " + problem.problem.url)
    return




#___________________________This part is for Atcoder____________________________________
import atcoder
import re

@bot.tree.command(
    name="atcoder_train_getproblem",
    description="Recommend an Atcoder problem"
)
async def atcoder_train_getproblem(interaction: discord.Interaction, min_rating: int, max_rating: int, hide_rating: bool = False, exclude: str = "smth"):
    await interaction.response.defer()
    user_id = interaction.user.id
    user = interaction.user
    if current_training_status.get(user_id) is not None:
        await interaction.followup.send("You are training on a problem. Keep training, or use train_giveup / train_completed")
        return

    exclude_type = re.split(r"[,\s]+", exclude)
    print(exclude_type)
    if oj_solved_problem.get(user_id) is None:
        oj_solved_problem[user_id] = []

    solved_problem = oj_solved_problem[user_id]
    problems = await atcoder.recommend_problems_for_user(min_rating = min_rating, max_rating = max_rating, exclude_type = exclude_type, solved_problem = solved_problem)
    if len(problems) == 0:
        await interaction.followup.send("Found no problem for user " + str(user))
        return

    chosen_problem = problems[0]
    current_training_status[user_id] = Problem(oj = "atcoder", problem = chosen_problem)
    await interaction.followup.send(f"{str(user)}, found a problem for you! \nProblem link: {chosen_problem.url}, rating = {chosen_problem.rating if hide_rating == False else '?'}")
    return

#__________________________This part is for QOJ_______________________________
import qojac
@bot.tree.command(
    name="qojac_train_getproblem",
    description="Recommend a QOJAC problem"
)
async def qojac_train_getproblem(interaction: discord.Interaction, min_rating: app_commands.Range[int, -1, 10], max_rating: app_commands.Range[int, -1, 10], hide_rating: bool = False):
    await interaction.response.defer()
    user_id = interaction.user.id
    user = interaction.user
    if current_training_status.get(user_id) is not None:
        await interaction.followup.send("You are training on a problem. Keep training, or use train_giveup / train_completed")
        return

    if oj_solved_problem.get(user_id) is None:
        oj_solved_problem[user_id] = []

    solved_problem = oj_solved_problem[user_id]
    problems = await qojac.recommend_problems_for_user(min_rating = min_rating, max_rating = max_rating, solved_problem = solved_problem)
    if len(problems) == 0:
        await interaction.followup.send("Found no problem for user " + str(user))
        return

    chosen_problem = problems[0]
    current_training_status[user_id] = Problem(oj = "qojac", problem = chosen_problem)
    await interaction.followup.send(f"{str(user)}, found a problem for you! \nProblem link: {chosen_problem.url}, rating = {chosen_problem.rating if hide_rating == False else '?'}")
    return

#__________________________QOJ problem fetching_____________________________
import sqlite3, aiohttp
from contextlib import closing
is_crawling = False
async def safe_discord_call(coro):
    try:
        return await coro
    except Exception as e:
        print(f"Discord communication failed: {e}")
        return None
@bot.tree.command(
    name="start_crawling",
    description="Crawl some QOJ problems (Admin only)"
)
async def start_crawling(interaction: discord.Interaction, max_id: int):
    global is_crawling
    status_message = None
    try:
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message(
                "You don't have permission to use this command!",
                ephemeral=True
            )
            return
        if is_crawling == True:
            await interaction.response.send_message(
                "You are crawling some problems!",
                ephemeral=True
            )
            return
        #Reading problem list
        with open("problem_list.txt", "r") as f:
            problem_list = set(int(line.strip()) for line in f)


        #Actually fetching problems
        is_crawling = True
        await safe_discord_call(interaction.response.defer())

        await safe_discord_call(
            interaction.followup.send("Received command")
        )

        status_message = await interaction.channel.send("Start crawling problems...")
        with closing(sqlite3.connect("qojac.db")) as conn:
            with conn:
                cursor = conn.cursor()
                #Create session
                headers = {
                    "User-Agent": "Mozilla/5.0"
                }
                iter = 0
                while True:
                    async with aiohttp.ClientSession(headers=headers) as session:
                        result = await qojac.crawl_next_problem(conn, cursor, session, problem_list)
                        if result <= -1:
                            #await status_message.edit(
                            #    content=f"Crawled failed temporary, rest for 5 min"
                            #)
                            #await asyncio.sleep(300)
                            continue
                        conn.commit()

                        remem = status_message
                        status_message = await safe_discord_call(
                            status_message.edit(
                                content=f"Crawled {iter+1} problems, "
                                        f"just crawled problem id {result}"
                            )
                        )
                        if status_message is None:   
                            status_message = remem
                        if result >= max_id:
                            break
                        #await asyncio.sleep(6)
                        iter += 1
                await safe_discord_call(interaction.channel.send(content="Crawled done / interrupted!"))
    except Exception as e:
        print(f"Crawling failed: {e}")
        try:
            await status_message.edit(
                content=f"Crawling failed: {e}"
            )
        except Exception:
            print("Could not update Discord status message.")
    finally:
        is_crawling = False

@bot.tree.command(
    name="fetch_problem_list",
    description="Fetch problem list"
)
async def fetch_problem_list(interaction: discord.Interaction, first_page: int, last_page: int):
    global is_crawling
    try:
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message(
                "You don't have permission to use this command!",
                ephemeral=True
            )
            return
        if is_crawling == True:
            await interaction.response.send_message(
                "You are crawling something!",
                ephemeral=True
            )
            return
        #Actually fetching problem list
        is_crawling = True
        await interaction.response.defer()
        await interaction.followup.send("Received command")
        status_message = await interaction.channel.send(
            "Start crawling problem list..."
        )
        num_problem = 0
        open("problem_list.txt", "w").close()
        for id in range(first_page, last_page + 1):
            num_problem += await qojac.fetch_one_page(id)
            await status_message.edit(
                content=f"Fetched {id-first_page+1}/{last_page-first_page+1} pages, "
                        f"with a total of {num_problem} problems"
            )
        await status_message.channel.send(content="List crawling done / interrupted!")

        
    except Exception as e:
        print(f"Crawling failed: {e}")
        try:
            await status_message.edit(
                content=f"Crawling failed: {e}"
            )
        except Exception:
            print("Could not update Discord status message.")
    finally:
        is_crawling = False
#__________________________Data backup_______________________________________

import os 
@bot.tree.command(
    name="backup",
    description="Backup the data. Admin only"
)
async def backup(interaction: discord.Interaction):
    if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message(
                "You don't have permission to use this command!",
                ephemeral=True
            )
            return
    
    os.makedirs("backup_data", exist_ok=True)
    with open(os.path.join("backup_data", "user_handle_list_codeforces.json"), "w") as f:
        json.dump(
            {user_id: list(handles) for user_id, handles in codeforces_account.items()},
            f,
            indent=4
        )
    with open(os.path.join("backup_data", "solved_problem_oj.json"), "w") as f:
        json.dump(
            {user_id: list(problemId) for user_id, problemId in oj_solved_problem.items()},
            f,
            indent=4
        )
    await interaction.response.send_message("Backup finished")

@bot.tree.command(
    name="load_backup",
    description="Load all backup data. Admin only"
)
async def load_backup(interaction: discord.Interaction):
    global codeforces_account, oj_solved_problem
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message(
            "You don't have permission to use this command!",
            ephemeral=True
        )
        return
    with open(os.path.join("backup_data", "user_handle_list_codeforces.json"), "r") as f:
        raw_data = json.load(f)
    codeforces_account = {
        int(user_id): set(handles)
        for user_id, handles in raw_data.items()
    }
    with open(os.path.join("backup_data", "solved_problem_oj.json"), "r") as f:
        raw_data = json.load(f)
    oj_solved_problem = {
        int(user_id): list(problemId)
        for user_id, problemId in raw_data.items()
    }
    existed_account.clear()
    for id, handle_list in codeforces_account.items():
        for handle in handle_list:
            existed_account.add(handle)

    await interaction.response.send_message("Loaded all the data")

#___________________________Run__________________________________________________
bot.run(TOKEN)