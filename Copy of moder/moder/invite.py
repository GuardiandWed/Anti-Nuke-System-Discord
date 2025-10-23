import discord
from discord.ext import commands, tasks
from discord.ui import Button, View
from datetime import datetime
import asyncio
from mongodbbase import *

voice_channel_ids = [
    1211008670780104716, 1211008712857227336, 1211008742196387860, 1211008780402425877,
    1211009110678442094, 1211009145172394034, 1214235367683788861, 1214235369680142346,
    1255200381999513724, 1255200464123990067, 1255200599675502734, 1255200627982602241,
    1255200766290034708, 1255200944485044284, 1255200995756081263
]

report_channel_id = 1270470245156655224
moderator_role_id = 1211015652114956421

class InviteModButton(Button):
    def __init__(self):
        super().__init__(label="Пригласить модерацию", style=discord.ButtonStyle.secondary)
        self.disabled = False

    async def callback(self, interaction: discord.Interaction):
        if self.disabled:
            await interaction.response.send_message("Эта кнопка уже использовалась недавно. Попробуйте позже.", ephemeral=True)
        else:
            self.disabled = True
            embed = discord.Embed(
                title="Приглашение модерации",
                description=f"{interaction.user.mention} пригласил модерацию в канал {interaction.channel.mention}",
                color=discord.Color(0x2f3136),
                timestamp=datetime.now()
            )
            embed.set_footer(text=f"ID: {interaction.user.id}")

            report_channel = interaction.guild.get_channel(report_channel_id)
            await report_channel.send(content=f"<@&{moderator_role_id}>", embed=embed)
            await interaction.response.send_message("Модерация была приглашена.", ephemeral=True)
            await asyncio.sleep(300)  # 5 minutes cooldown
            self.disabled = False

async def create_or_update_embed(channel):
    embed = discord.Embed(
        description=(
            "Если вашему общению мешает какой-то из участников голосового канала, руководствуйтесь кнопками ниже или "
            "напишите жалобу на пользователя командой\n\n"
            "```/репорт @user```\n\n"
            "в канале <#1221567594629173269>\n\n"
            "Вызов модерации без причины понесёт за собой наказание"
        ),
        color=discord.Color(0x2f3136)
    )

    view = View(timeout = 1000000000)
    button = InviteModButton()
    view.add_item(button)

    server_data = db.invite_moderator.find_one({"server_id": channel.guild.id})
    if server_data:
        channel_data = next((ch for ch in server_data["channels"] if ch["channel_id"] == channel.id), None)
        if channel_data:
            try:
                message = await channel.fetch_message(channel_data["message_id"])
                await message.edit(embed=embed, view=view)
            except discord.NotFound:
                message = await channel.send(embed=embed, view=view)
                channel_data["message_id"] = message.id
                db.invite_moderator.update_one(
                    {"server_id": channel.guild.id},
                    {"$set": {"channels": server_data["channels"]}},
                    upsert=True
                )
        else:
            message = await channel.send(embed=embed, view=view)
            server_data["channels"].append({"channel_id": channel.id, "message_id": message.id})
            db.invite_moderator.update_one(
                {"server_id": channel.guild.id},
                {"$set": {"channels": server_data["channels"]}},
                upsert=True
            )
    else:
        message = await channel.send(embed=embed, view=view)
        db.invite_moderator.update_one(
            {"server_id": channel.guild.id},
            {"$set": {"channels": [{"channel_id": channel.id, "message_id": message.id}]}},
            upsert=True
        )

class InviteModeration(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.update_embeds.start()
    
    @commands.Cog.listener()
    async def on_ready(self):
        await self.update_embeds()

    @tasks.loop(hours=1)
    async def update_embeds(self):
        for channel_id in voice_channel_ids:
            channel = self.bot.get_channel(channel_id)
            if channel is not None:
                await create_or_update_embed(channel)
                            

def setup(bot):
    bot.add_cog(InviteModeration(bot))

