import discord
from discord import File
from discord.ext import commands, tasks
from easy_pil import Canvas, Editor, Font, load_image
from mongodbbase import *
from apscheduler.schedulers.background import BackgroundScheduler
from cfg import *
from bot import *

async def update_voice_online():
    guild = await bot.fetch_guild(1168316446670069841)

    with open(f'./gg.png', 'rb') as f:
        await guild.edit(banner=f.read())

    guild = bot.get_guild(1168316446670069841)
    
    # Calculate total members in voice and stage channels
    voice_members = sum(len(vc.members) for vc in guild.voice_channels)
    stage_members = sum(len(sc.members) for sc in guild.stage_channels)
    total_members = voice_members + stage_members

    background = Editor("./banner.png")

    poppins_big = Font('Font.otf', size=180)
    background.text((1250, 470), f"{total_members}", font=poppins_big, color="white", align="center")

    background.save("./gg.png")

    with open(f'./gg.png', 'rb') as f:
        await guild.edit(banner=f.read())
