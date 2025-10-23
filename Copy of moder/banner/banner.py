import discord
from discord import File
from discord.ext import commands, tasks
from easy_pil import Canvas, Editor, Font, load_image
from mongodbbase import *
from apscheduler.schedulers.background import BackgroundScheduler
from cfg import *
from bot import *
from secondary.banner_def import *
from checks import *


class banner_taks(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.update_voice_loop.start()

   
        
    

    @commands.Cog.listener()
    async def on_application_command_error(self, ctx: discord.ApplicationContext, error):
        if isinstance(error, commands.CheckFailure):
            await ctx.respond("Данная команда вам не доступна!", ephemeral=True)
        else:
            # Log the error or handle other types of errors here
            print(f"An error occurred: {error}")    

    @commands.slash_command(name='clearbanner',description = "Обновить баннер")
    @proverka_dev()
    async def clearbanner(self, ctx: discord.ApplicationContext):
        try:
            await ctx.defer(ephemeral=True)
            await update_voice_online()
            
            await ctx.send_followup(content=f"Баннер обновлён..." , ephemeral=True)
        except Exception as e:
            await ctx.respond(f"***!!!ОШИБКА!!!*** - {e}", ephemeral = True)


    @tasks.loop(minutes=2)
    async def update_voice_loop(self):
        try:

            await update_voice_online()
        except Exception as e:
            print(f"[voice update]: {e}")

   

def setup(bot):
    bot.add_cog(banner_taks(bot))