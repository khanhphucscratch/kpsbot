#This part is coded by ChatGPT. I'm super bad at designing something, so I decided to prompt LLM. This is a rare exception
import discord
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