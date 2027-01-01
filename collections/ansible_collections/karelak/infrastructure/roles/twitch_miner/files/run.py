import logging

from colorama import Fore
from TwitchChannelPointsMiner import TwitchChannelPointsMiner
from TwitchChannelPointsMiner.classes.Chat import ChatPresence
from TwitchChannelPointsMiner.classes.entities.Bet import (
    BetSettings,
    Condition,
    DelayMode,
    FilterCondition,
    OutcomeKeys,
    Strategy,
)
from TwitchChannelPointsMiner.classes.entities.Streamer import (
    StreamerSettings,
)
from TwitchChannelPointsMiner.classes.Settings import FollowersOrder, Priority
from TwitchChannelPointsMiner.logger import ColorPalette, LoggerSettings

miner = TwitchChannelPointsMiner(
    username="kirelak",
    claim_drops_startup=True,
    priority=[
        Priority.DROPS,
        Priority.STREAK,
        Priority.ORDER,
    ],
    enable_analytics=False,
    disable_ssl_cert_verification=False,
    disable_at_in_nickname=False,
    logger_settings=LoggerSettings(
        save=True,
        console_level=logging.INFO,
        console_username=True,
        auto_clear=True,
        time_zone="Europe/London",
        file_level=logging.INFO,
        emoji=True,
        less=True,
        colored=True,
        color_palette=ColorPalette(
            STREAMER_online="GREEN",
            streamer_offline="red",
            BET_wiN=Fore.MAGENTA,
        ),
    ),
    streamer_settings=StreamerSettings(
        make_predictions=True,
        follow_raid=True,
        claim_drops=True,
        claim_moments=True,
        watch_streak=True,
        community_goals=True,
        chat=ChatPresence.NEVER,
        bet=BetSettings(
            strategy=Strategy.SMART,
            percentage=5,
            percentage_gap=20,
            max_points=50000,
            stealth_mode=True,
            delay_mode=DelayMode.FROM_END,
            delay=6,
            minimum_points=20000,
            filter_condition=FilterCondition(
                by=OutcomeKeys.TOTAL_USERS,
                where=Condition.LTE,
                value=800,
            ),
        ),
    ),
)


miner.mine(
    followers=True,
    followers_order=FollowersOrder.DESC,
)
