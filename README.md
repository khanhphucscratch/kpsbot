Dev note (current version: v4.0)

_________________________________________________________________________
v1.0
Basically a bot that I decided to develop in my free time

It's made just for randomize Codeforces problem

New features (that I haven't seen in any other bot):
 - can include many Codeforces handle for each users (useful for someone with many alt accounts like me hehe)
 - You could hide current problem rating (I do need this feature a lot)
 - You could say Hello to anyone! (I coded that just to test if my bot can connect with Discord properly, because I'm new to this. But I decided to keep that anyway)
Sus thing:
 - I made this in a single morning, with no background knowledge, so I didn't have time to
 learn fancy thing such as sqlite. So if I refresh my bot, all the data will be lost immediately

 I combat this partially with /backup and /load_backup, two admin-only comment that will 
 backup handle lists for all users. Everything else (training progress, etc) is loss (I mean, I could backup that too, but I'm too lazy to implement that hehe)
 - This bot has a security flaw: If a user verify a handle, but then cannot verify that handle, and they don't comment /verify again, that handle will be lost (no one could 
 register for that handle again). This is because I restricted a handle to be registered
 by only 1 user at a time (because of security issue). I could fix this, but I'm too lazy 
 to fix it hehe. I will only use this bot in my personal server (which has like 2 or 3 people anyway)
 - It's currently relying on API calls to Codeforces, which is restricted at 1 call for every 2 seconds. I need 1 API call to load all problems, and 1 API call for each handle to load all submissions. I cached all problems, and only reset it for every 30 minutes, so we could discard the first API call. But it still mean 6 seconds if you have 3 handles, and 8 seconds if you are unlucky and my bot need to fetch new problem. Added a few seconds of processing, and my bot is painfully slow. But yeah, I don't care, I'm too lazy to implement everything

Basic features

- /hello (name): The bot will say "Hello (name)"

- /add_handle (handle): Connect that handle to your username. The bot will ask you to do something, and after you are done, use /verify_handle to complete

- /verify_handle: Look above

- /show_handle_list: show all handles that are associated to you

- /train_getproblem (min_rating) (max_rating) (hide_rating) (minimum_id): random a problem rated in [min_rating, max_rating]. The rating won't be shown to you if hide_rating = True. minimum_id is for you if you want to random newer problems only (minimum_id = 1500 mean problems like 1499A will be discarded)

- /train_giveup: give up your current problem

- /train_complete: After you got Accepted, use this, it will verify for you

- /current_problem: Get the problem that you are currently solving


v2.0: I integrated my bot with Atcoder! (another evening wasted)

New features:

- /atcoder_train_getproblem: Get an Atcoder problem

Edited features:
- /current_problem: Now you could see your current problem, even with Atcoder!

- /train_giveup: Nothing changed, you could use it even with Atcoder problems

- /train_complete: Because of some technical issues (or because I'm just a noob at this), I cannot get access to Atcoder API, so I did something pretty weird: If you solved that problem, just call train_complete, we will trust you, and we won't give you that problem again

- /backup: Now I also back up atcoder solved problems list for each user

- /load_backup: Will load the backup automatically, I updated this to deal with new /backup features

v2.1: Just organize backup data neatly inside a subfolder

v2.2: Fixed some important security issues (that existed and noted from v1.0)

v2.3: Bug fixed
______________________________________________________________________________________________
v3.0: Now I integrated QOJ (another evening wasted)
New features:

- /qojac_train_getproblem: Get a QOJAC problem. The problem's difficulty are from 0 to 10. -1 if that problem doesn't have a difficulty

- /start_crawling: Because qoj don't have a convenient api, and is protected by Cloudflare, I decided to crawl from relia.uk (a lone of qoj.ac without Cloudflare) instead! The crawling process will take several days if run continuously, so I decided to do it from time to time
All other related features are updated!

______________________________________________________________________________________________
v4.0: Huge update: Finally I integrated sqlite3 into this!
Now it's okay when the bot reset

- /load_backup is additive: A user exists in db but not exist in backup file won't be deleted.
Also, it's compatible with old backup format!
_____________________________________________________________________________________________
Todo list:
- Fix atcoder problem id parsing bug: it have an error with tenka1_2014_qualB_d

- Bug fix: If a user tries to verify a non-existent handle, it will have an error handling it (maybe, I haven't tested that yet)