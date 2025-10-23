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

hash_color = "#2f3136"
line = "\u200B\n" + "\u2500" * 40 + "\n\u200B"



def check(m):
    return m.mentions


class history(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name='history', description='Посмотреть историю нарушений', guild_ids=[1168316446670069841])
    
    @proverka_moderator()
    async def history(self, ctx: discord.ApplicationContext, member: discord.Member):
        try:
            user_profile = db.profile.find_one({"member.member_id": member.id})
            if not user_profile or 'economy' not in user_profile or 'history' not in user_profile['economy']:
                await ctx.respond("У этого пользователя нет истории нарушений.", ephemeral=True)
                return

            history_records = user_profile['economy']['history']
            if not history_records:
                await ctx.respond("У этого пользователя нет истории нарушений.", ephemeral=True)
                return

            pages = [history_records[i:i + 5] for i in range(0, len(history_records), 5)]
            current_page = 0

            embed = self.create_embed(pages[current_page], member, current_page, len(pages))
            view = self.create_view(ctx, pages, current_page, member)

            await ctx.respond(embed=embed, view=view)

        except Exception as e:
            await ctx.respond(f"* **Ошибка. Проверьте, настроили ли вы кфг файлы ролей и каналов!\n\n{e}\n\n" + ctx.author.name, ephemeral=True)

    def create_embed(self, records, member, page, total_pages):
        embed = discord.Embed(title=f'История нарушений {member.display_name}', color=int(hash_color.strip('#'), 16))
        try:
            embed.set_thumbnail(url=member.avatar.url)
        except:
            embed.set_thumbnail(url=ctx.guild.icon.url)
        embed.set_footer(text=f'Страница {page + 1} из {total_pages}')
        for record in records:
            type_readable = self.get_readable_type(record["type"])
            embed.add_field(
                name=f'Нарушение от {record["lastdate"]}',
                value=f'**Тип**: {type_readable} | **Причина**: {record["reason"]}| **Выдал**: <@{record["moderator"]}>\n\n',
                inline=False
            )

 
        return embed

    def create_view(self, ctx, pages, current_page, member):
        view = View()

        previous_button = Button(label='Предыдущая', style=discord.ButtonStyle.secondary, custom_id='previous')
        next_button = Button(label='Следующая', style=discord.ButtonStyle.secondary, custom_id='next')

        async def previous_callback(interaction: discord.Interaction):
            if interaction.user == ctx.author:
                nonlocal current_page
                current_page -= 1
                embed = self.create_embed(pages[current_page], member, current_page, len(pages))
                await interaction.response.edit_message(embed=embed, view=view)

        async def next_callback(interaction: discord.Interaction):
            if interaction.user == ctx.author:
                nonlocal current_page
                current_page += 1
                embed = self.create_embed(pages[current_page], member, current_page, len(pages))
                await interaction.response.edit_message(embed=embed, view=view)

        previous_button.callback = previous_callback
        next_button.callback = next_callback

        if current_page > 0:
            view.add_item(previous_button)
        if current_page < len(pages) - 1:
            view.add_item(next_button)

        select_menu = Select(placeholder="Удалить нарушение", min_values=1, max_values=1, options=[
            discord.SelectOption(label=f'{self.get_readable_type(record["type"])} | {record["lastdate"]}', value=str(index)) for index, record in enumerate(pages[current_page])
        ])

        async def select_callback(interaction: discord.Interaction):
            if interaction.user == ctx.author:
                selected_index = int(select_menu.values[0])
                record_to_delete = pages[current_page][selected_index]
                db.profile.update_one({"member.member_id": member.id}, {"$pull": {"economy.history": record_to_delete}})
                embed = discord.Embed(title="Нарушение удалено!",color=int(hash_color.strip('#'), 16))
                await interaction.response.edit_message(embed=embed, view = None)

        select_menu.callback = select_callback

        view.add_item(select_menu)
        return view
    
    def get_readable_type(self, type_code):
        types = {
            "pred": "Предупреждение",
            "mute": "Мут",
            "cmute": "Чат-Мут",
            "ban": "Бан",
            "warn": "Варн"
        }
        return types.get(type_code, type_code)


def setup(bot):
  bot.add_cog(history(bot))  