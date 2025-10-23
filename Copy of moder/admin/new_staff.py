import discord
from discord.ext import commands, tasks
from discord.ui import Button, View, Select, Modal, InputText
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
import asyncio
from checks import *
from mongodbbase import *
class ApplicationModal(Modal):
    def __init__(self, role_name, role_id, submit_callback):
        super().__init__(title=f"Заявка на {role_name}")
        self.role_id = role_id
        self.add_item(InputText(label="Имя, Сколько лет, Откуда", placeholder="Введите данные"))
        self.add_item(InputText(label="Часовой пояс", placeholder="Введите данные"))
        self.add_item(InputText(label="Был ли опыт на данной должности и какой?", placeholder="Введите данные"))
        self.add_item(InputText(label="Сколько часов вы готовы уделять серверу?", placeholder="Введите данные"))
        self.add_item(InputText(label="Какой ваш пик активности?", placeholder="Введите данные"))
        self.submit_callback = submit_callback

    async def callback(self, interaction: discord.Interaction):
        data = [field.value for field in self.children]
        await self.submit_callback(interaction, self.role_id, data)

class Recruitment(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.scheduler = AsyncIOScheduler()
        self.scheduler.add_job(self.update_recruitment_message, IntervalTrigger(hours=1))
        self.scheduler.start()

    @commands.Cog.listener()
    async def on_ready(self):
        await self.update_recruitment_message()

    async def update_recruitment_message(self):
        await self.bot.wait_until_ready()
        channel = self.bot.get_channel(1211005657289859092)
        if channel is None:
            print("Канал не найден. Повторная попытка через 1 минуту.")
            await asyncio.sleep(60)
            await self.update_recruitment_message()
            return

        message = await channel.fetch_message(1270764253330276435)

        guild = message.guild

        roles = {
            "helper": guild.get_role(1259795968258215956),
            "eventer": guild.get_role(1211015663490039828),
            "closemod": guild.get_role(1211016198507208785),
            "tribunmod": guild.get_role(1223360746382032928),
            "creative": guild.get_role(1245804519368167550),
            "content_maker": guild.get_role(1245804396454084609),
            "support": guild.get_role(1211024762306957433),
            "moderator": guild.get_role(1211015652114956421),
            "control": guild.get_role(1262404716420136994),
        }

        select = Select(
            placeholder="Выберите должность",
            options=[
                discord.SelectOption(label="Helper", value="helper"),
                discord.SelectOption(label="Eventer", value="eventer"),
                discord.SelectOption(label="Closemod", value="closemod"),
                discord.SelectOption(label="TribuneMod", value="tribunmod"),
                discord.SelectOption(label="Creative", value="creative"),
                discord.SelectOption(label="Content Maker", value="content_maker"),
                discord.SelectOption(label="Support", value="support"),
                discord.SelectOption(label="Moderator", value="moderator"),
                discord.SelectOption(label="Control", value="control")
            ]
        )

        async def select_callback(interaction: discord.Interaction):
            role_name = select.values[0]
            role_id = roles[role_name].id
            modal = ApplicationModal(role_name, role_id, self.submit_application)
            await interaction.response.send_modal(modal)

        select.callback = select_callback

        view = View(timeout = 100000000)
        view.add_item(select)

        await message.edit(view=view)

    @commands.slash_command(name="набор", description="Отправить информацию о наборе в персонал сервера")
    
    @proverka_dev()
    async def recruitment(self, ctx: discord.ApplicationContext):
        guild = ctx.guild

        roles = {
            "helper": guild.get_role(1259795968258215956),
            "eventer": guild.get_role(1211015663490039828),
            "closemod": guild.get_role(1211016198507208785),
            "tribunmod": guild.get_role(1223360746382032928),
            "creative": guild.get_role(1245804519368167550),
            "content_maker": guild.get_role(1245804396454084609),
            "support": guild.get_role(1211024762306957433),
            "moderator": guild.get_role(1211015652114956421),
            "control": guild.get_role(1262404716420136994),
        }

        embed = discord.Embed(
            title="**Набор в персонал сервера**",
            description=(
                "> Список **должностей** и **требований** вы можете увидеть ниже.\n\n"
                f"{roles['moderator'].mention} — занимаются модерацией голосовых каналов\n"
                f"{roles['control'].mention} — занимаются модерацией текстовых каналов\n"
                f"{roles['support'].mention} — занимаются верификацией участников\n"
                f"{roles['eventer'].mention} — занимаются проведением мероприятий\n"
                f"{roles['closemod'].mention} — организуют закрытые игры\n"
                f"{roles['tribunmod'].mention} — организуют развлекательные трибуны\n"
                f"{roles['creative'].mention} — занимаются уютным уголком\n"
                f"{roles['content_maker'].mention} — занимаются продвижением сервера\n"
                f"{roles['helper'].mention} — занимаются бампами сервера\n\n"
                "**Общие требования:**\n\n"
                "- Быть готовым уделять серверу минимум 2 часа в день\n"
                "- 16 полных лет (бывают исключения)\n"
                "- Умение работать в команде\n"
                "- Желание учиться и развиваться\n"
                "- Тут расписаны не все требования, если вы хотите узнать о них подробнее, то выберите ниже заявку и прочитайте их."
            ),
            color=discord.Color(0x2f3136)
        )
        embed.set_footer(text="Более подробно ознакомиться с обязанностями ролей можно у Мастеров, Кураторов или Администратора данной ветки.")

        embed.set_image(url='https://cdn.discordapp.com/attachments/1268272607426379877/1270763402159194205/-1.png?ex=66b4e224&is=66b390a4&hm=8f7a9732a286a239961d576e625ad1d1af516d013736f685533097bfe67c5fa3&')

        select = Select(
            placeholder="Выберите должность",
            options=[
                discord.SelectOption(label="Helper", value="helper"),
                discord.SelectOption(label="Eventer", value="eventer"),
                discord.SelectOption(label="Closemod", value="closemod"),
                discord.SelectOption(label="TribuneMod", value="tribunmod"),
                discord.SelectOption(label="Creative", value="creative"),
                discord.SelectOption(label="Content Maker", value="content_maker"),
                discord.SelectOption(label="Support", value="support"),
                discord.SelectOption(label="Moderator", value="moderator"),
                discord.SelectOption(label="Control", value="control")
            ]
        )

        async def select_callback(interaction: discord.Interaction):
            role_name = select.values[0]
            role_id = roles[role_name].id
            modal = ApplicationModal(role_name, role_id, self.submit_application)
            await interaction.response.send_modal(modal)

        select.callback = select_callback

        view = View(timeout = 100000000)
        view.add_item(select)

        channel_to_send = ctx.guild.get_channel(1211005657289859092)

        await channel_to_send.send(embed=embed, view=view)

    async def submit_application(self, interaction: discord.Interaction, role_id: int, data: list):
        roles_channels = {
            "1211015652114956421": 1270439207151734875,  # moderator
            "1262404716420136994": 1270426062807105536,  # control
            "1211024762306957433": 1270460160803868724,  # support
            "1245804396454084609": 1270461797391925319,  # contentmaker
            "1245804519368167550": 1271128054126739496,  # creative 
            "1223360746382032928": 1270077648311287870,  # tribunemode
            "1211016198507208785": 1270318745893601290,  # closemod
            "1211015663490039828": 1273364327373602929,  # eventer 
            "1259795968258215956": 1270478593901854750  # helper
        }

        roles_view = {
            "1211015652114956421": 1256995686180982844,  # moderator
            "1262404716420136994": 1256995689217527889,  # control
            "1211024762306957433": 1256995691394236516,  # support
            "1245804396454084609": 1256995692753195058,  # contentmaker
            "1245804519368167550": 1256995690073297017,  # creative
            "1223360746382032928": 1259442613556088863,  # tribunemode
            "1211016198507208785": 1256995690387869697,  # closemod
            "1211015663490039828": 1256995687628017745,  # eventer
            "1259795968258215956": 1259798915944022067  # helper
        }

        role = interaction.guild.get_role(role_id)
        channel = self.bot.get_channel(roles_channels[f'{role_id}'])
        role_to_mention = interaction.guild.get_role(roles_view[f'{role_id}'])

        member = interaction.user
        created_at = member.created_at.strftime("%d/%m/%Y")
        joined_at = member.joined_at.strftime("%d/%m/%Y")
        embed = discord.Embed(
            title=f"Заявка на {role.name}",
            color=discord.Color(0x2f3136)
        )
        embed.add_field(name="", value=f"> **Участник**\n* {member.mention}\n* **ID:** {member.id}", inline=True)
        embed.add_field(name="", value=f"> **Аккаунт:**\n* **Дата создания аккаунта:** {created_at}\n* **Дата вступления на сервер:** {joined_at}", inline=True)
        embed.add_field(name="Имя, Сколько лет, Откуда", value=f"```{data[0]}```", inline=False)
        embed.add_field(name="Часовой пояс", value=f"```{data[1]}```", inline=False)
        embed.add_field(name="Был ли опыт на данной должности и какой?", value=f"```{data[2]}```", inline=False)
        embed.add_field(name="Сколько часов вы готовы уделять серверу?", value=f"```{data[3]}```", inline=False)
        embed.add_field(name="Какой ваш праймтайм (Основное время когда вы активны)?", value=f"```{data[4]}```", inline=False)
        embed.set_footer(text=f"Заявка подана: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}")

        accept_button = Button(label="Принять", style=discord.ButtonStyle.success)
        reject_button = Button(label="Отклонить", style=discord.ButtonStyle.danger)

        async def accept_callback(interaction: discord.Interaction):
            await self.accept_application(interaction, member, role, channel, embed)

        async def reject_callback(interaction: discord.Interaction):
            await self.reject_application(interaction, member, role, channel, embed)

        accept_button.callback = accept_callback
        reject_button.callback = reject_callback

        view = View(timeout = 100000000)
        view.add_item(accept_button)
        view.add_item(reject_button)

        message = await channel.send(content=f"{role_to_mention.mention}", embed=embed, view=view)
        await interaction.response.send_message("Ваша заявка успешно отправлена!", ephemeral=True)

    async def accept_application(self, interaction: discord.Interaction, member: discord.Member, role: discord.Role, channel: discord.TextChannel, embed: discord.Embed):
        accept_user = interaction.user

        notify_embed = discord.Embed(
            title=f"Заявка на {role.name} принята",
            description=f"Ваша заявка на пост {role.name} на сервере {interaction.guild.name} была рассмотрена пользователем {accept_user.mention}. Ожидайте сообщение от администратора!",
            color=discord.Color.green()
        )
        notify_embed.set_footer(text=f"Дата: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}")

        await member.send(embed=notify_embed)

        accept_button = Button(label="Выдать роль", style=discord.ButtonStyle.success)

        reject_button = Button(label="Отклонить", style=discord.ButtonStyle.danger)

        async def reject_callback(interaction: discord.Interaction):
            await self.reject_application(interaction, member, role, channel, embed)

        async def give_role_callback(interaction: discord.Interaction):
            await self.give_role(interaction, member, role)

        reject_button.callback = reject_callback

        accept_button.callback = give_role_callback

        view = View(timeout = 100000000)
        view.add_item(accept_button)
        view.add_item(reject_button)

        embed.set_footer(text=f"Принято: {accept_user.display_name} | Дата: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}")
        await interaction.message.edit(embed=embed, view=view)
        await interaction.response.send_message("Заявка принята.", ephemeral=True)

    async def reject_application(self, interaction: discord.Interaction, member: discord.Member, role: discord.Role, channel: discord.TextChannel, embed: discord.Embed):
        reject_user = interaction.user
        embed.set_footer(text=f"Отклонено: {reject_user.display_name} | Дата: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}")

        await interaction.message.edit(embed=embed, view=None)
        await interaction.response.send_message("Заявка отклонена.", ephemeral=True)

    async def give_role(self, interaction: discord.Interaction, member: discord.Member, role: discord.Role):
        roles = {
            "helper": 1259795968258215956,
            "eventer": 1211015663490039828,
            "closemod": 1211016198507208785,
            "tribunmod": 1223360746382032928,
            "creative": 1245804519368167550,
            "content_maker": 1245804396454084609,
            "support": 1211024762306957433,
            "moderator": 1211015652114956421,
            "control": 1262404716420136994
        }

        user_id = member.id
        server_id = interaction.guild.id
        date_added = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        staff_data = {
            "member_id": user_id,
            "server_id": server_id,
            "date_added": date_added,
            "stats": {},
            "online": {
                "mon": 0,
                "tue": 0,
                "wed": 0,
                "thu": 0,
                "fri": 0,
                "sat": 0,
                "sun": 0
            },
            "warnings": {
                "warns": 0,
                "preds": 0
            },
            "main_time": 'День'
        }

        role_names = {
            "・Control": "control",
            "・Moderator": "v",
            "・Support": "support",
            "・Content maker": "content_maker",
            "・Creative": "creative",
            "・TribuneMod": "tribunmod",
            "・Closemod": "closemod",
            "・Eventer": "eventer",
            "・Helper": "helper"
        }

        role_name_db = role_names[role.name]
        

        staff_role = interaction.guild.get_role(1211021715958800434)
        if role.id in [1211015652114956421, 1262404716420136994]:  # moderator, control
            staff_data["stats"].update({"mutes": 0, "preds": 0, "warns": 0, "bans": 0})
            specific_role = interaction.guild.get_role(role.id)
            db[role_name_db].insert_one(staff_data)
            await member.add_roles(specific_role)
            if staff_role not in member.roles:
                await member.add_roles(staff_role)
        elif role.id == 1211024762306957433:  # support
            staff_data["stats"].update({"verifes": 0, "nones": 0, "score": 0, "scorecount": 0})
            specific_role = interaction.guild.get_role(role.id)
            db.support.insert_one(staff_data)
            await member.add_roles(specific_role)
            if staff_role not in member.roles:
                await member.add_roles(staff_role)
        else:
            specific_role = interaction.guild.get_role(role.id)
            db[role_name_db].insert_one(staff_data)
            await member.add_roles(specific_role)
            if staff_role not in member.roles:
                await member.add_roles(staff_role)

        await interaction.response.edit_message(content=f"Роль {role.name} была выдана {member.display_name}.", view=None)

def setup(bot):
    bot.add_cog(Recruitment(bot))
