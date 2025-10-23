import discord
from discord.ext import commands
from discord.ui import Select, View, Button
from datetime import datetime, timedelta
from random import randint
from mongodbbase import *

def check(m):
    return m.mentions

class create(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_voice_state_update(self, before, after, member):
        profile = db.profile.find_one({"member.member_id": before.id})
        if profile is None:
            member_data = {
                "server_id": before.guild.id,
                "member_id": before.id,
                "member_name": before.name,
                "roles": [role.id for role in member.roles if role != before.guild.default_role]
            }
            online = {
                "messages": 1,
                "voiceonline": 0,
                "voicem": 0,
                "top": 0,
            }
            economy = {
                "balance": 0,
                "bank": 0,
                "level": 0,
                "xp": 0,
                "daily": 0,
                "daily_last": "None",
                "transfer": [],
                "history": [],
                "work": [],
                "needxp": 10,
            }
            verifed = {
                "verifed": False,
                "author_id": None,
                "author_name": None,
                "date": None,
            }

            db.profile.insert_one(
                {
                    "member": member_data,
                    "online": online,  
                    "economy": economy,
                    "verifed": verifed,
                }
            )

    @commands.Cog.listener()
    async def on_message(self, ctx: discord.Message):
        profile = db.profile.find_one({"member.member_id": ctx.author.id})
        if profile is None:
            member_data = {
                "server_id": ctx.guild.id,
                "member_id": ctx.author.id,
                "member_name": ctx.author.name,
                "roles": [role.id for role in ctx.author.roles if role != ctx.guild.default_role]
            }
            online = {
                "messages": 1,
                "voiceonline": 0,
                "voicem": 0,
                "top": 0,
            }
            economy = {
                "balance": 0,
                "bank": 0,
                "level": 0,
                "xp": 0,
                "daily": 0,
                "daily_last": "None",
                "transfer": [],
                "history": [],
                "work": [],
                "needxp": 10,
            }
            verifed = {
                "verifed": False,
                "author_id": None,
                "author_name": None,
                "date": None,
            }

            db.profile.insert_one(
                {
                    "member": member_data,
                    "online": online,  
                    "economy": economy,
                    "verifed": verifed,
                }
            )
        elif profile is not None:
            messages = profile['online']['messages']
            messages += 1
            db.profile.update_one({"member.member_id": ctx.author.id}, {"$set": {'online.messages': messages}})

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        profile = db.profile.find_one({"member.member_id": member.id})
        if profile is None:
            member_data = {
                "server_id": member.guild.id,
                "member_id": member.id,
                "member_name": member.name,
                "roles": [role.id for role in member.roles if role != member.guild.default_role]
            }
            online = {
                "messages": 1,
                "voiceonline": 0,
                "voicem": 0,
                "top": 0,
            }
            economy = {
                "balance": 0,
                "bank": 0,
                "level": 0,
                "xp": 0,
                "daily": 0,
                "daily_last": "None",
                "transfer": [],
                "history": [],
                "work": [],
                "needxp": 10,
            }
            verifed = {
                "verifed": False,
                "author_id": None,
                "author_name": None,
                "date": None,
            }

            db.profile.insert_one(
                {
                    "member": member_data,
                    "online": online,  
                    "economy": economy,
                    "verifed": verifed,
                }
            )
        else:
            # Reassign roles

             
            role_ids = profile["member"].get("roles", [])
            roles = [member.guild.get_role(role_id) for role_id in role_ids if member.guild.get_role(role_id)]
            await member.add_roles(*roles)

            # Update roles in case there are any changes
            db.profile.update_one(
                {"member.member_id": member.id},
                {"$set": {"member.roles": [role.id for role in member.roles if role != member.guild.default_role]}}
            )

    @commands.Cog.listener()
    async def on_member_update(self, before: discord.Member, after: discord.Member):
        if before.roles != after.roles:
            updated_roles = [role.id for role in after.roles if role != after.guild.default_role]
            db.profile.update_one(
                {"member.member_id": after.id},
                {"$set": {"member.roles": updated_roles}}
            )


def setup(bot):
    bot.add_cog(create(bot))
