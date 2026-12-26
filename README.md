# KPSBot


A Discord bot designed to help users practice competitive programming by randomly selecting problems from various online judges.

**Current version: v4.0**

KPSBot started as a small personal project: a simple Codeforces problem randomizer. Over time, it grew to support multiple online judges, multiple handles per user, automatic submission verification, problem crawling, and persistent storage using SQLite.

Originally developed just for fun. Somehow, it became a much bigger project than expected. 

---

## Features

### Multi-account support

- Register multiple Codeforces handles for a single Discord user.
- Supports multiple accounts on Codeforces
- Handle verification to ensure users actually own their accounts.
- Prevents the same handle from being registered by multiple users simultaneously.

This is particularly useful for people with multiple competitive programming accounts (like me hehe).

## Supported Online Judges

KPSBot currently supports three online judges:

- **Codeforces:** Full integration, including account registration, handle verification, problem selection, and automatic submission verification.
- **AtCoder:** Problem selection and training progress tracking. Problem completion relies on user confirmation because of API access limitations.
- **QOJ:** Problem selection and training progress tracking, using a locally crawled problem database.

**Important:** Account registration and verification are currently supported for Codeforces only. AtCoder and QOJ accounts cannot currently be linked to Discord users.

## Account Management

KPSBot allows users to register multiple Codeforces handles under a single Discord account.

This is particularly useful for competitive programmers who maintain multiple accounts.

Available commands:

| Command | Description |
|---|---|
| `/add_handle` | Register a Codeforces handle. |
| `/verify_handle` | Complete the handle verification process. |
| `/delete_handle` | Remove a registered Codeforces handle. |
| `/show_handle_list` | Display all Codeforces handles associated with your Discord account. |

AtCoder and QOJ currently do not have account registration or verification functionality.
### Training features

- Randomly select problems within a specified rating range.
- Hide problem ratings to avoid influencing your expectations.
- Filter problems using a minimum problem ID.
- Keep track of your current training problem.
- Give up on a problem when necessary.
- Verify whether a problem has been solved.

### Persistent storage

Starting from v4.0, KPSBot uses SQLite3 to store data.

Your training progress and registered accounts now survive bot restarts!

### Backup and recovery

- `/backup`: Back up user data.
- `/load_backup`: Restore data from a backup.
- Backup restoration is additive: existing database entries that are absent from the backup won't be deleted.
- Supports the old backup format for backward compatibility.

---

## Commands

### General

| Command | Description |
|---|---|
| `/hello name` | Say hello to someone! |

### Account management

| Command | Description |
|---|---|
| `/add_handle handle` | Register a new Codeforces handle. |
| `/verify_handle` | Complete the handle verification process. |
| `/delete_handle handle` | Delete a registered handle. |
| `/show_handle_list` | Show all handles associated with your Discord account. |

### Codeforces training

| Command | Description |
|---|---|
| `/train_getproblem` | Randomly select a Codeforces problem. |
| `/train_giveup` | Give up your current problem. |
| `/train_complete` | Verify that you've solved your current problem. |
| `/current_problem` | Display your current training problem. |

`/train_getproblem` supports the following parameters:

- `min_rating`: Minimum problem rating.
- `max_rating`: Maximum problem rating.
- `hide_rating`: Whether to hide the problem's rating.
- `minimum_id`: Minimum problem ID, useful for filtering out older problems.

### AtCoder training

| Command | Description |
|---|---|
| `/atcoder_train_getproblem` | Randomly select an AtCoder problem. |

The general training commands, including `/current_problem`, `/train_giveup`, and `/train_complete`, also support AtCoder problems.

**Note:** AtCoder completion is currently based on user confirmation because of API access limitations. The bot trusts users when they report that they've solved a problem.

### QOJ training

| Command | Description |
|---|---|
| `/qojac_train_getproblem` | Randomly select a QOJ problem. |
| `/start_crawling` | Start crawling the QOJ problem database (admin only). |
| `/fetch_problem_list` | Specify all pages that you will crawl on the web. This is made to avoid loading non existing problems (admin only). |

QOJ problem difficulties range from 0 to 10. Problems without a known difficulty are assigned a rating of -1.

### Administration and data management

| Command | Description |
|---|---|
| `/backup` | Back up user data. |
| `/load_backup` | Restore user data from a backup. |
| `/general_info` | Some global info about the bot (just for fun) |
---

## Technical Overview

### Database

Starting from v4.0, KPSBot uses SQLite3 instead of relying entirely on in-memory data.

This means that restarting the bot no longer wipes out registered accounts and training progress.

### Codeforces API

KPSBot relies on the Codeforces API to retrieve problem and submission information.

To avoid unnecessary API requests, the problem database is cached and refreshed every 30 minutes.

Codeforces API rate limitations can still make some operations relatively slow, especially when users have multiple registered handles.

### AtCoder

AtCoder integration uses a different completion mechanism from Codeforces because of API access limitations.

### QOJ

QOJ does not provide a convenient API for the information needed by KPSBot, and its website is protected by Cloudflare.

Instead of accessing QOJ directly, KPSBot crawls problem information from [relia.uk](https://relia.uk/), a mirror of QOJ.ac.

Crawling the entire problem database can take several days if performed continuously, so it is intended to be run periodically rather than on every request.

---

# Development History

A small project that somehow kept growing.

## v1.0 — The Beginning

Basically, a bot that I decided to develop in my free time.

It was initially made just to randomize Codeforces problems.

### New features

- Support multiple Codeforces handles for each Discord user.
- Hide the current problem's rating.
- `/hello`: Say hello to anyone!

The `/hello` command was originally created just to test whether I could connect a bot to Discord properly. I was new to Discord bot development at the time, but decided to keep it anyway.

### Known issues and limitations

**1. No persistent storage**

I developed this bot in a single morning, without much background knowledge. I didn't have time to learn fancy things such as SQLite.

Consequently, restarting the bot would erase all data immediately.

I partially addressed this using two admin-only commands:

- `/backup`
- `/load_backup`

These commands could back up registered handles for all users. Everything else, including training progress, would still be lost.

I could have backed that up too, but I was too lazy to implement it hehe.

**2. Handle verification security issue**

There was a security flaw in the handle verification process.

If a user started verifying a handle but failed to complete verification, that handle could become permanently unavailable for registration by other users.

This happened because I restricted each handle to being registered by only one user at a time.

I knew how to fix it, but was too lazy to do so. The bot was only intended for my personal server, which had around 2–3 people anyway.

**3. Slow API requests**

Codeforces API requests are rate-limited to approximately one request every two seconds.

The bot needs:
- One API request to load all problems.
- One API request for each registered handle to retrieve submissions.

The problem database is cached for 30 minutes, so the first request can usually be avoided.

However, with three handles, the process could still take at least six seconds, and potentially eight seconds if a fresh problem database was needed.

Add some processing time, and the bot becomes painfully slow.

But yeah, I didn't really care at that point.

---

## v2.0 — AtCoder Integration

Another evening wasted!

Integrated the bot with AtCoder.

### New features

- `/atcoder_train_getproblem`: Randomly select an AtCoder problem.

### Updated features

- `/current_problem`: Now supports AtCoder problems.
- `/train_giveup`: Works with both Codeforces and AtCoder.
- `/train_complete`: Since I couldn't get access to the AtCoder API needed for automatic verification, I decided to trust users when they report that they've solved a problem.
- `/backup`: Now also backs up each user's AtCoder solved problem list.
- `/load_backup`: Updated to support the new backup format.

## v2.1 — Backup Organization

Reorganized backup data into a separate subfolder to keep things neat.

## v2.2 — Security Improvements

Fixed several important security issues that had existed since v1.0.

## v2.3 — Bug Fixes

General bug fixes.

---

## v3.0 — QOJ Integration

Another evening wasted!

Integrated QOJ (QOJ.ac) into the bot.

### New features

- `/qojac_train_getproblem`: Randomly select a QOJ problem.
- QOJ problem difficulty ranges from 0 to 10, with -1 indicating an unknown difficulty.
- `/start_crawling`: Start crawling the QOJ problem database.

### Why crawling?

QOJ does not provide a convenient API for retrieving the information I need, and its website is protected by Cloudflare.

I decided to crawl [relia.uk](https://relia.uk/), a QOJ mirror without Cloudflare protection, instead.

Crawling the entire problem database can take several days if performed continuously, so I decided to run it periodically.

All relevant training features were updated to support QOJ.

---

## v4.0 — SQLite Integration

**A huge update!**

Many more evening wasted!

Finally integrated SQLite3 into the project.

KPSBot can now survive bot restarts without losing its data.

### New features and improvements

- Replaced in-memory data storage with SQLite3.
- User accounts and training progress now persist across restarts.
- `/load_backup` is now additive.

Previously, restoring a backup could potentially overwrite or remove existing data.

Now, users who exist in the database but are absent from the backup file won't be deleted.

- Backward compatibility with the old backup format.

---

# Roadmap / TODO

Some things I still need to fix:

- [ ] **AtCoder problem ID parsing bug:** There is a parsing error with `tenka1_2014_qualB_d`.
- [ ] **Handle verification error handling:** Attempting to verify a non-existent handle may cause an error. This still needs proper testing.

More features may come in future versions. Or maybe I'll just get lazy again.

---

*Developed for fun, competitive programming practice, and the occasional waste of an evening.*

*Made with ❤️ by khanhphucscratch*

*First created: 13/11/2026*
