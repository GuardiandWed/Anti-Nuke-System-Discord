import discord
from discord.ext import commands
from discord.interactions import Interaction
from discord.ui import Select, View, Button 
from discord.commands import Option
import datetime
from random import randint
from mongodbbase import *
import asyncio
from checks import *
from cfg import *
from bot import *
import random
import string
hash_color = "#b199f2"
line = "\u200B\n" + "\u2500" * 40 + "\n\u200B"



async def modal_cfg_1(ctx: discord.ApplicationContext):
    try:
        find_cfg = cfg.cfg.find_one({"server.server_id": ctx.guild.id})
        class cfg_modal(discord.ui.Modal): 
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.add_item(discord.ui.InputText(label='Роль чат мута[ID]', placeholder='1075163021925679135', min_length=1, max_length=30))
                self.add_item(discord.ui.InputText(label='Роль войс мута[ID]', placeholder='1075163021925679135', min_length=1, max_length=30))
                self.add_item(discord.ui.InputText(label='Роль предупреждения[ID]', placeholder='1075163021925679135', min_length=1, max_length=30))
                self.add_item(discord.ui.InputText(label='Роль варна[ID]', placeholder='1075163021925679135', min_length=1, max_length=30))
                self.add_item(discord.ui.InputText(label='Роль бана[ID]', placeholder='1075163021925679135', min_length=1, max_length=30))
            async def callback(self, interaction: Interaction):
                chat_mute_role: int = int(self.children[0].value)
                voice_mute_role: int = int(self.children[1].value)
                pred_role: int = int(self.children[2].value)
                warn_role: int = int(self.children[3].value)
                ban_role: int = int(self.children[4].value)

                if not find_cfg:
                    cfg.cfg.insert_one(
                            {
                                "server": {
                                    "server_id": ctx.guild.id,
                                    "server_name": ctx.guild.name
                                },
                                "chat_mute_role": chat_mute_role,
                                "log_channels": {
                                    "mod_channel": None,
                                    "verif_channel": None,
                                    "non_verif_channel": None,
                                },
                                "voice_mute_role": voice_mute_role,
                                "pred_role": pred_role,
                                "warn_role": warn_role,
                                "ban_role": ban_role,
                                "role_new": None,
                                "role_girl": None,
                                "role_man": None,
                                "role_none": None,
                                "roles": {
                                    "ROLEMODERATOR": None,
                                    "ROLECONTROL": None,
                                    "ROLESUPPORT": None,
                                    "ROLEADMIN": None,
                                    "ROLEMASTER": None,
                                    "ROLECURATOR": None,
                                    "ROLEDEVELOPER": None,
                                    "ROLESTAFF": None,
                                }
                            }
                        )

                else:
                    cfg.cfg.update_one({"server.server_id": ctx.guild.id}, {"$set": {
                            "chat_mute_role": chat_mute_role,
                            "voice_mute_role": voice_mute_role,
                            "pred_role": pred_role,
                            "warn_role": warn_role,
                            "ban_role": ban_role,
                        }})
                await interaction.response.send_message("КФГ установлено!")
                                   
        await ctx.response.send_modal(cfg_modal(title="Настройка кфг с ролями наказаний"))
    except Exception as e:
        await ctx.respond(f"# ***!!!ОШИБКА!!!***\n*{e}*")




async def modal_cfg_2(ctx: discord.ApplicationContext):
    try:
        find_cfg = cfg.cfg.find_one({"server.server_id": ctx.guild.id})
        class cfg_modal(discord.ui.Modal): 
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.add_item(discord.ui.InputText(label='Канал логов модерации[ID]', placeholder='1075163021925679135', min_length=1, max_length=30))
                self.add_item(discord.ui.InputText(label='Канал логов верификации[ID]', placeholder='1075163021925679135', min_length=1, max_length=30))
                self.add_item(discord.ui.InputText(label='Канал логов недопуска[ID]', placeholder='1075163021925679135', min_length=1, max_length=30))
            async def callback(self, interaction: Interaction):
                log_channel: int = int(self.children[0].value)
                verif_channel: int = int(self.children[1].value)
                non_verif_channel: int = int(self.children[2].value)

                if not find_cfg:
                    cfg.cfg.insert_one(
                            {
                                "server": {
                                    "server_id": ctx.guild.id,
                                    "server_name": ctx.guild.name
                                },
                                "chat_mute_role": None,
                                "log_channels": {
                                    "mod_channel": log_channel,
                                    "verif_channel": verif_channel,
                                    "non_verif_channel": non_verif_channel,
                                },
                                "voice_mute_role": None,
                                
                                "pred_role": None,
                                "warn_role": None,
                                "ban_role": None,
                                "role_new": None,
                                "role_girl": None,
                                "role_man": None,
                                "role_none": None,
                                "roles": {
                                    "ROLEMODERATOR": None,
                                    "ROLECONTROL": None,
                                    "ROLESUPPORT": None,
                                    "ROLEADMIN": None,
                                    "ROLEMASTER": None,
                                    "ROLECURATOR": None,
                                    "ROLEDEVELOPER": None,
                                    "ROLESTAFF": None,
                                }
                            }
                        )

                else:
                    cfg.cfg.update_one({"server.server_id": ctx.guild.id}, {"$set": {
                            "log_channels.mod_channel": log_channel,
                            "log_channels.verif_channel": verif_channel,
                            "log_channels.non_verif_channel": non_verif_channel,
                        }})
                await interaction.response.send_message("КФГ установлено!")
                                   
        await ctx.response.send_modal(cfg_modal(title="Настройка кфг с каналами логов"))
    except Exception as e:
        await ctx.respond(f"# ***!!!ОШИБКА!!!***\n*{e}*")


async def modal_cfg_3(ctx: discord.ApplicationContext):
    try:
        find_cfg = cfg.cfg.find_one({"server.server_id": ctx.guild.id})
        class cfg_modal(discord.ui.Modal): 
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.add_item(discord.ui.InputText(label='Роль модератора[ID]', placeholder='1075163021925679135', min_length=1, max_length=25))
                self.add_item(discord.ui.InputText(label='Роль контрола[ID]', placeholder='1075163021925679135', min_length=1, max_length=25))
                self.add_item(discord.ui.InputText(label='Роль саппорта[ID]', placeholder='1075163021925679135', min_length=1, max_length=25))
                self.add_item(discord.ui.InputText(label='Роль мастера[ID]', placeholder='1075163021925679135', min_length=1, max_length=25))
                self.add_item(discord.ui.InputText(label='Роль куратора[ID]', placeholder='1075163021925679135', min_length=1, max_length=25))
            async def callback(self, interaction: Interaction):
                ROLEMODERATOR: int = int(self.children[0].value)
                ROLECONTROL: int = int(self.children[1].value)
                ROLESUPPORT: int = int(self.children[2].value)
                ROLEMASTER: int = int(self.children[3].value)
                ROLECURATOR: int = int(self.children[4].value)

                if not find_cfg:
                    cfg.cfg.insert_one(
                            {
                                "server": {
                                    "server_id": ctx.guild.id,
                                    "server_name": ctx.guild.name
                                },
                                "chat_mute_role": None,
                                "log_channels": {
                                    "mod_channel": None,
                                    "verif_channel": None,
                                    "non_verif_channel": None,
                                },
                                "voice_mute_role": None,
                                "pred_role": None,
                                "warn_role": None,
                                "ban_role": None,
                                "role_new": None,
                                "role_girl": None,
                                "role_man": None,
                                "role_none": None,
                                "roles": {
                                    "ROLEMODERATOR": ROLEMODERATOR,
                                    "ROLECONTROL": ROLECONTROL,
                                    "ROLESUPPORT": ROLESUPPORT,
                                    "ROLEMASTER": ROLEMASTER,
                                    "ROLECURATOR": ROLECURATOR,
                                }
                            }
                        )

                else:
                    cfg.cfg.update_one({"server.server_id": ctx.guild.id}, {"$set": {
                            "roles.ROLEMODERATOR": ROLEMODERATOR,
                            "roles.ROLECONTROL": ROLECONTROL,
                            "roles.ROLESUPPORT": ROLESUPPORT,
                            "roles.ROLEMASTER": ROLEMASTER,
                            "roles.ROLECURATOR": ROLECURATOR,
                        }})
                await interaction.response.send_message("КФГ установлено!")
                                   
        await ctx.response.send_modal(cfg_modal(title="Настройка кфг с ролями стаффа"))
    except Exception as e:
        await ctx.respond(f"# ***!!!ОШИБКА!!!***\n*{e}*")


async def modal_cfg_4(ctx: discord.ApplicationContext):
    try:
        find_cfg = cfg.cfg.find_one({"server.server_id": ctx.guild.id})
        class cfg_modal(discord.ui.Modal): 
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.add_item(discord.ui.InputText(label='Роль девочки[ID]', placeholder='1075163021925679135', min_length=1, max_length=25))
                self.add_item(discord.ui.InputText(label='Роль мальчика[ID]', placeholder='1075163021925679135', min_length=1, max_length=25))
                self.add_item(discord.ui.InputText(label='Роль недопуска[ID]', placeholder='1075163021925679135', min_length=1, max_length=25))
                self.add_item(discord.ui.InputText(label='Роль новенького[ID]', placeholder='1075163021925679135', min_length=1, max_length=25))
            async def callback(self, interaction: Interaction):
                ROLEMAN: int = int(self.children[0].value)
                ROLEGIRL: int = int(self.children[1].value)
                ROLENEW: int = int(self.children[2].value)
                ROLENONE: int = int(self.children[3].value)

                if not find_cfg:
                    cfg.cfg.insert_one(
                            {
                                "server": {
                                    "server_id": ctx.guild.id,
                                    "server_name": ctx.guild.name
                                },
                                "chat_mute_role": None,
                                "log_channels": {
                                    "mod_channel": None,
                                    "verif_channel": None,
                                    "non_verif_channel": None,
                                },
                                "voice_mute_role": None,
                                "pred_role": None,
                                "warn_role": None,
                                "ban_role": None,
                                "role_new": ROLENEW,
                                "role_girl": ROLEGIRL,
                                "role_man": ROLEMAN,
                                "role_none": ROLENONE,
                                "roles": {
                                    "ROLEMODERATOR": None,
                                    "ROLECONTROL": None,
                                    "ROLESUPPORT": None,
                                    "ROLEMASTER": None,
                                    "ROLECURATOR": None,
                                }
                            }
                        )

                else:
                    cfg.cfg.update_one({"server.server_id": ctx.guild.id}, {"$set": {
                            "role_new": ROLENEW,
                            "role_girl": ROLEGIRL,
                            "role_man": ROLEMAN,
                            "role_none": ROLENONE,

                        }})
                await interaction.response.send_message("КФГ установлено!")
                                   
        await ctx.response.send_modal(cfg_modal(title="Настройка кфг ролей верификации"))
    except Exception as e:
        await ctx.respond(f"# ***!!!ОШИБКА!!!***\n*{e}*")