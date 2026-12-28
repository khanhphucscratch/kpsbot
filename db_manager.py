import sqlite3

conn = sqlite3.connect("kpsbot.db")
cursor = conn.cursor()
def init():

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS codeforces_accounts (
        user_id INTEGER NOT NULL,
        handle TEXT NOT NULL UNIQUE,
        PRIMARY KEY (user_id, handle)
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS validating_account (
        user_id INTEGER PRIMARY KEY,
        handle TEXT NOT NULL UNIQUE,
        timestamp INTEGER NOT NULL
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS training_status (
        user_id INTEGER PRIMARY KEY,
        oj TEXT,
        problem_id TEXT,
        problem_url TEXT,
        rating INTEGER,
        problem_name TEXT,
        problem_signature TEXT
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS oj_solved_problems (
        user_id INTEGER,
        problem_signature TEXT,
        PRIMARY KEY (user_id, problem_signature)
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS global_variables(
        variable_name TEXT PRIMARY KEY,
        value INTEGER
    )""")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_list(
        user_id INTEGER PRIMARY KEY,
        num_solved_problem INTEGER
    )""")
    conn.commit()
init()

#________________________________________Codeforces account manager___________________________________


def add_account(user_id: int, handle: str):
    cursor.execute("""
        INSERT OR IGNORE INTO codeforces_accounts
        (user_id, handle)
        VALUES (?, ?)
    """, (user_id, handle))
    conn.commit()

def get_accounts(user_id: int):
    cursor.execute("""
        SELECT handle
        FROM codeforces_accounts
        WHERE user_id = ?
    """, (user_id,))

    return set(row[0] for row in cursor.fetchall())

def remove_account(user_id: int, handle: str):
    cursor.execute("""
        DELETE FROM codeforces_accounts
        WHERE user_id = ? AND handle = ?
    """, (user_id, handle))
    conn.commit()

def get_backup_codeforces_handle():
    cursor.execute("""SELECT user_id, handle FROM codeforces_accounts""")
    return cursor.fetchall()

def check_existed_handle(handle: str) -> bool:
    cursor.execute("""
        SELECT 1
        FROM codeforces_accounts
        WHERE handle = ?
        LIMIT 1
    """, (handle,))

    return cursor.fetchone() is not None

#_______________________________Codeforces account validation manager_______________________________

def get_validating_account(user_id):
    cursor.execute("""SELECT handle, timestamp from validating_account
                    WHERE user_id = ?""", (user_id, ))
    return cursor.fetchone()

def add_validating_record(user_id, handle, timestamp):
    cursor.execute("""INSERT INTO validating_account
                    (user_id, handle, timestamp) 
                    VALUES(?, ?, ?)""", (user_id, handle, timestamp))
    conn.commit()
def remove_validating_record(user_id):
    cursor.execute("""
        DELETE FROM validating_account
        WHERE user_id = ?
    """, (user_id,))
    conn.commit()

def find_user_verifying_handle(handle):
    cursor.execute("""SELECT user_id, timestamp FROM validating_account WHERE handle = ?""", (handle,))
    return cursor.fetchone()

#_________________________________Current training manager________________________________________

def get_training_status(user_id):
    cursor.execute("""SELECT * from training_status
                        WHERE user_id = ?""", (user_id, ))
    return cursor.fetchone()

def add_training_status(user_id, problem):
    oj = problem.oj
    if oj == "codeforces":
        problem_id = f"{problem.problem.contestId}{problem.problem.index}"
        problem_url = problem.problem.url
        rating = problem.problem.rating
        problem_name = problem.problem.name
        problem_signature = problem_id
    elif oj == "atcoder":
        problem_id = problem.problem.problemId
        problem_url = problem.problem.url
        rating = problem.problem.rating
        problem_name = problem_id
        problem_signature = problem.problem.signature()
    elif oj == "qojac":
        problem_id = problem.problem.problemId
        problem_url = problem.problem.url
        rating = problem.problem.rating
        problem_name = problem.problem.problemName
        problem_signature = problem.problem.signature()
    else:
        pass
    cursor.execute("""INSERT OR REPLACE INTO training_status
                    (user_id, oj, problem_id, problem_url, rating, problem_name, problem_signature)
                    VALUES (?, ?, ?, ?, ?, ?, ?)""", 
                    (user_id, oj, problem_id, problem_url, rating, problem_name, problem_signature))
    conn.commit()

def remove_training_status(user_id):
    cursor.execute("""DELETE FROM training_status WHERE user_id = ?""", (user_id, ))
    conn.commit()

#________________________________________User solved problems manager_________________________________
def get_solved_list(user_id):
    cursor.execute("""SELECT problem_signature from oj_solved_problems
                            WHERE user_id = ?""", (user_id, ))
    return [row[0] for row in cursor.fetchall()]

def add_solved_problem(user_id, problem_signature):
    cursor.execute("""INSERT OR IGNORE INTO oj_solved_problems
                    (user_id, problem_signature)
                    VALUES (?, ?)""", (user_id, problem_signature))
    conn.commit()

def get_backup_solved_problem_list():
    cursor.execute("""SELECT * FROM oj_solved_problems""")
    return cursor.fetchall()

#______________________________________________Some random tracker__________________________________
def add_a_global_counter(name, addval):
    cursor.execute("""SELECT value FROM global_variables
                    WHERE variable_name = ?""", (name, ))
    result = cursor.fetchone()
    if result is not None:
        addval += result[0]

    cursor.execute("""INSERT OR REPLACE INTO global_variables
                    (variable_name, value)
                    VALUES (?, ?)""", (name, addval))
    conn.commit()

def add_a_new_user(user_id):
    cursor.execute("""INSERT OR IGNORE INTO user_list
                    (user_id, num_solved_problem)
                    VALUES (?, ?)""", (user_id, 0))
    conn.commit()

def add_one_to_user_solved_problem(user_id):
    cursor.execute("""SELECT num_solved_problem FROM user_list WHERE user_id = ?""", (user_id, ))
    result = cursor.fetchone()[0]
    cursor.execute("""INSERT OR REPLACE INTO user_list
                        (user_id, num_solved_problem)
                        VALUES (?, ?)""", (user_id, result + 1))
    conn.commit()

def get_user_ranklist():
    cursor.execute("""SELECT * FROM user_list ORDER BY num_solved_problem DESC""")
    return cursor.fetchall()

def log_all_information():
    data = []
    #Number of users:
    cursor.execute("""SELECT COUNT(*) FROM user_list""")
    data.append(("Number of users", cursor.fetchone()[0]))
    #All other global variables
    cursor.execute("""SELECT * FROM global_variables""")
    add = cursor.fetchall()
    for i in add:
        data.append(i)
    return data