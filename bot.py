import os
import discord, sqlite3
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
import db_manager

@bot.tree.command(
    name="hello",
    description="Say hello to someone!"
)
async def say_hello(interaction: discord.Interaction, name: str):
    await interaction.response.send_message("Hello " + name)

import json

#Account manager
expired_time = 300
import asyncio, time, codeforces
account_lock = asyncio.Lock()
@bot.tree.command(
    name="add_handle",
    description="Add a Codeforces handle"
)
async def add_handle(interaction: discord.Interaction, handle: str):
    await interaction.response.defer()
    async with account_lock:
        user_id = interaction.user.id
        current_handle_list = db_manager.get_accounts(user_id)
        if len(current_handle_list) >= 3:
            await interaction.followup.send("No more than 3 accounts for each user")
            return
        curtime = int(time.time())

        curstate = db_manager.get_validating_account(user_id)
        if curstate is not None:
            ltime = curstate[1]
            db_manager.remove_validating_record(user_id)
            if curtime > ltime + expired_time:
                await interaction.followup.send("Last verification expired, verifying new account")
            else:
                await interaction.followup.send("Be careful. You are verifying another account. This with nullify that process")
        if db_manager.check_existed_handle(handle) is True:
            await interaction.followup.send("Registered handle, please choose another handle")
            return

        handle_history = db_manager.find_user_verifying_handle(handle)
        if handle_history is not None:
            ltime = handle_history[1]
            last_user = handle_history[0]
            if ltime + expired_time < curtime:
                db_manager.remove_validating_record(last_user)
            else:
                await interaction.followup.send("This handle is being validated by someone else")
                return

        db_manager.add_validating_record(user_id, handle, curtime)
        msg = f"{handle}, you have 5 minutes to submit a compile error to this problem: https://codeforces.com/problemset/problem/4/A \nAfter that, use /handle_verify to complete verifying your handle"
        await interaction.followup.send(msg)

@bot.tree.command(
    name="verify_handle",
    description="Verify a Codeforces handle"
)
async def verify_handle(interaction: discord.Interaction):
    await interaction.response.defer()
    async with account_lock:

        user = interaction.user
        user_id = interaction.user.id
        curstate = db_manager.get_validating_account(user_id)
        if curstate is None:
            await interaction.followup.send("You are verifying no handle. Use /add_handle first")
            return
        handle = curstate[0]
        ltime = curstate[1]
        if time.time() > ltime + expired_time:
            db_manager.remove_validating_record(user_id)
            await interaction.followup.send("Verification expired")
            return
        result = await codeforces.verifying_account(handle, ltime, ltime + expired_time)
        if result == False:
            await interaction.followup.send("Find no submission to verify " + handle)
            return

        db_manager.remove_validating_record(user_id)
        db_manager.add_account(user_id, handle)
        msg = "Sucessfully added handle " + handle + " to " + str(user)
        await interaction.followup.send(msg)


@bot.tree.command(
    name="delete_handle",
    description="Delete current handle"
)
async def delete_handle(interaction: discord.Interaction, handle: str):
    user = interaction.user
    user_id = interaction.user.id
    current_handle_list = db_manager.get_accounts(user_id)
    if handle not in current_handle_list:
        await interaction.response.send_message("Find no such registered handle")
        return
    db_manager.remove_account(user_id, handle)
    await interaction.response.send_message(f"Deleted handle {handle} for user {str(user)}")


@bot.tree.command(
    name="show_handle_list",
    description="See all current handle"
)
async def show_handle_list(interaction: discord.Interaction):
    user = interaction.user
    user_id = interaction.user.id
    current_handle_list = db_manager.get_accounts(user_id)

    msg = ""
    for handle in current_handle_list:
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
    current_status = db_manager.get_training_status(user_id)
    if current_status is not None:
        await interaction.followup.send("You are training on a problem. Keep training, or use train_giveup / train_completed")
        return

    handle_list = db_manager.get_accounts(user_id)
    recommended_problem = await codeforces.recommend_problems_for_user(handle_list, min_rating = min_rating, max_rating = max_rating, minimum_id = minimum_id)
    if len(recommended_problem) == 0:
        await interaction.followup.send("Found no problem")
        return

    chosen_problem = recommended_problem[0]
    db_manager.add_training_status(user_id, Problem(oj = "codeforces", problem = chosen_problem))
    await interaction.followup.send(f"{str(user)}, Found a problem for you! \nProblem link: {chosen_problem.url}, rating = {chosen_problem.rating if hide_rating == False else '?'}")

    db_manager.add_a_new_user(user_id)
    db_manager.add_a_global_counter("Number of Codeforces problems generated", 1)
    return
@bot.tree.command(
    name = "train_giveup",
    description="Giveup your current problem"
)

#This should also work with atcoder
async def train_giveup(interaction: discord.Interaction):
    await interaction.response.defer()
    user_id = interaction.user.id
    current_status = db_manager.get_training_status(user_id)
    if current_status is None:
        await interaction.followup.send("Find no ongoing problem")
        return

    user_id, oj, problem_id, problem_url, rating, problem_name, problem_signature = current_status
    msg = f"Give up on problem {problem_name} \nrating: {rating}" 
    db_manager.remove_training_status(user_id)
    await interaction.followup.send(msg)
    db_manager.add_a_global_counter("Number of problems skipped", 1)
    return

#This is modified to work with Atcoder problems and QOJ problems
@bot.tree.command(
    name = "train_completed",
    description="Completed your current problem"
)
async def train_completed(interaction: discord.Interaction):
    await interaction.response.defer()
    user = interaction.user
    user_id = interaction.user.id
    current_status = db_manager.get_training_status(user_id)
    if current_status is None:
        await interaction.followup.send("Find no ongoing problem")
        return

    user_id, oj, problem_id, problem_url, rating, problem_name, problem_signature = current_status
    if oj == "codeforces":
        def splitter(s):
            p = 0
            while p < len(s) and '0' <= s[p] <= '9':
                p += 1
            return s[:p], s[p:]
        problem_code = splitter(problem_id)
        handle_list = db_manager.get_accounts(user_id)

        result = await codeforces.check_if_accepted(handle_list, problem_code)
        if result == True:
            msg = f"{user} got Accepted on problem: {problem_url} \nrating: {rating}"
            db_manager.remove_training_status(user_id)
            await interaction.followup.send(msg)
            db_manager.add_a_global_counter("Number of Codeforces problems solved", 1)
            db_manager.add_a_global_counter("Number of problems solved", 1)
            db_manager.add_one_to_user_solved_problem(user_id)
        else:
            await interaction.followup.send("Found no Accepted submission. Continue your training!")
        return
    else:
        db_manager.add_solved_problem(user_id, problem_signature)
        msg = f"{user} got Accepted on problem: {problem_name} \nrating: {rating}"
        db_manager.remove_training_status(user_id)
        await interaction.followup.send(msg)
        db_manager.add_a_global_counter("Number of problems solved", 1)
        db_manager.add_one_to_user_solved_problem(user_id)

@bot.tree.command(
    name = "current_problem",
    description="Your current problem"
)

#This also work with atcoder
async def current_problem(interaction: discord.Interaction):
    user = interaction.user
    user_id = interaction.user.id
    current_state = db_manager.get_training_status(user_id)
    if current_state is None:
        await interaction.response.send_message("You are not currently solving a problem")
        return

    user_id, oj, problem_id, problem_url, rating, problem_name, problem_signature = current_state
    await interaction.response.send_message("User " + str(user) + " is solving problem " + problem_url)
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
    current_state = db_manager.get_training_status(user_id)
    if current_state is not None:
        await interaction.followup.send("You are training on a problem. Keep training, or use train_giveup / train_completed")
        return

    exclude_type = re.split(r"[,\s]+", exclude)
    print(exclude_type)

    solved_problem = db_manager.get_solved_list(user_id)
    problems = await atcoder.recommend_problems_for_user(min_rating = min_rating, max_rating = max_rating, exclude_type = exclude_type, solved_problem = solved_problem)
    if len(problems) == 0:
        await interaction.followup.send("Found no problem for user " + str(user))
        return

    chosen_problem = problems[0]
    db_manager.add_training_status(user_id, Problem(oj = "atcoder", problem = chosen_problem))
    await interaction.followup.send(f"{str(user)}, found a problem for you! \nProblem link: {chosen_problem.url}, rating = {chosen_problem.rating if hide_rating == False else '?'}")
    db_manager.add_a_global_counter("Number of Atcoder problems generated", 1)
    db_manager.add_a_new_user(user_id)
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
    current_state = db_manager.get_training_status(user_id)
    if current_state is not None:
        await interaction.followup.send("You are training on a problem. Keep training, or use train_giveup / train_completed")
        return

    solved_problem = db_manager.get_solved_list(user_id)
    problems = await qojac.recommend_problems_for_user(min_rating = min_rating, max_rating = max_rating, solved_problem = solved_problem)
    if len(problems) == 0:
        await interaction.followup.send("Found no problem for user " + str(user))
        return

    chosen_problem = problems[0]
    db_manager.add_training_status(user_id, Problem(oj = "qojac", problem = chosen_problem))
    await interaction.followup.send(f"{str(user)}, found a problem for you! \nProblem link: {chosen_problem.url}, rating = {chosen_problem.rating if hide_rating == False else '?'}")
    db_manager.add_a_global_counter("Number of QOJ problems generated", 1)
    db_manager.add_a_new_user(user_id)
    return

#__________________________QOJ problem fetching_____________________________
import aiohttp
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
    await interaction.response.defer()
    if not interaction.user.guild_permissions.administrator:
            await interaction.followup.send(
                "You don't have permission to use this command!",
                ephemeral=True
            )
            return
    
    os.makedirs("backup_data", exist_ok=True)
    with open(os.path.join("backup_data", "user_handle_list_codeforces.json"), "w", encoding="utf-8") as f:
        data = db_manager.get_backup_codeforces_handle()
        actual_map = {}
        for user_id, handle in data:
            if user_id not in actual_map:
                actual_map[user_id] = set()
            actual_map[user_id].add(handle)
        json.dump(
            {user_id: list(handles) for user_id, handles in actual_map.items()},
            f,
            indent=4
        )
    with open(os.path.join("backup_data", "solved_problem_oj.json"), "w", encoding="utf-8") as f:
        data = db_manager.get_backup_solved_problem_list()
        actual_map = {}
        for user_id, problem_signature in data:
            if user_id not in actual_map:
                actual_map[user_id] = set()
            actual_map[user_id].add(problem_signature)
        json.dump(
            {user_id: list(problem_signature) for user_id, problem_signature in actual_map.items()},
            f,
            indent=4
        )
    await interaction.followup.send("Backup finished")

@bot.tree.command(
    name="load_backup",
    description="Load all backup data. Admin only"
)
async def load_backup(interaction: discord.Interaction):
    await interaction.response.defer()
    #Load_backup is additive
    global oj_solved_problem
    if not interaction.user.guild_permissions.administrator:
        await interaction.followup.send(
            "You don't have permission to use this command!",
            ephemeral=True
        )
        return
    with open(os.path.join("backup_data", "user_handle_list_codeforces.json"), "r") as f:
        raw_data = json.load(f)
    for user_id, handles in raw_data.items():
        user_id = int(user_id)
        handles = set(handles)
        for handle in handles:
            db_manager.add_account(user_id, handle)
        
    with open(os.path.join("backup_data", "solved_problem_oj.json"), "r") as f:
        raw_data = json.load(f)
    for user_id, problem_signatures in raw_data.items():
        user_id = int(user_id)
        problem_signatures = set(problem_signatures)
        for signature in problem_signatures:
            db_manager.add_solved_problem(user_id, signature)

    await interaction.followup.send("Loaded all the data")

#______________________________________Some data just for fun_________________________________
@bot.tree.command(
    name="general_info",
    description="All general info. Just for fun"
)
async def general_info(interaction: discord.Interaction):
    data = db_manager.log_all_information()
    msg = ""
    for name, value in data:
        msg += f"{name}: {value}\n"
    await interaction.response.send_message(msg)
    return

#This part is coded by ChatGPT. I'm super bad at designing something, so I decided to prompt LLM. This is a rare exception
async def create_leaderboard(user_id, data):
    """
    data: list of (user_id, solved_count)
    Assumption: data is sorted by solved_count descending.
    """

    if not data:
        return discord.Embed(
            title="🏆 Problem Solving Leaderboard",
            description="No data yet!",
            color=discord.Color.gold()
        )

    total = len(data)

    # Calculate competition rankings
    rank_idx = []
    current_rank = 1

    for i in range(total):
        if i > 0 and data[i-1][1] != data[i][1]:
            current_rank = i + 1

        rank_idx.append(current_rank)

    # Find user's statistics
    user_data = next(
        ((uid, solved) for uid, solved in data if uid == user_id),
        None
    )

    embed = discord.Embed(
        title="🏆 Problem Solving Leaderboard",
        color=discord.Color.gold()
    )

    if user_data is not None:
        solved = user_data[1]
        rank = rank_idx[next(
            i for i, (uid, _) in enumerate(data) if uid == user_id
        )]

        below = sum(1 for uid, count in data if count >= solved)
        percentile = below / total * 100

        embed.add_field(
            name="📊 Your Statistics",
            value=(
                f"**Current rank:** #{rank}\n"
                f"**Problems solved:** {solved}\n"
                f"**Percentile:** {percentile:.1f}%"
            ),
            inline=False
        )

    # Top 10 leaderboard
    medals = ["🥇", "🥈", "🥉"]

    lines = [
        f"{'RANK':<6} | {'USER':<20} | {'SOLVED':>8}",
        "-" * 36
    ]

    for i, (uid, solved) in enumerate(data[:10]):
        rank_display = (
            medals[rank_idx[i] - 1]
            if rank_idx[i] <= 3
            else f"#{rank_idx[i]}"
        )

        lines.append(
            f"{rank_display:<4} <@{uid}> — {solved} solved"
        )

    embed.add_field(
        name="🏅 Top 10",
        value="\n".join(lines),
        inline=False
    )

    embed.set_footer(
        text=f"{total} participants | Keep climbing! 🚀"
    )

    return embed
#Now back to my actual code
@bot.tree.command(
    name="show_ranklist",
    description="Show ranklist"
)
async def show_ranklist(interaction: discord.Interaction):
    await interaction.response.defer()
    user_id = interaction.user.id
    data = db_manager.get_user_ranklist()
    msg = await create_leaderboard(user_id, data)
    await interaction.followup.send(embed=msg, allowed_mentions=discord.AllowedMentions.none())
    return
#___________________________Run__________________________________________________
bot.run(TOKEN)