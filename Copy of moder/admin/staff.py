import discord
from discord.ext import commands
from discord.ui import Button, View, Modal, InputText, Select
from datetime import datetime
from mongodbbase import *
from checks import *
from discord.commands import Option
from bot import *
# Словарь для отображения русских названий ролей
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

role_names = {
    "helper": "Хелпер",
    "eventer": "Ивентер",
    "closemod": "Клоузмод",
    "tribunmod": "Трибунмод",
    "creative": "Креатив",
    "content_maker": "Контент-мейкер",
    "support": "Саппорт",
    "moderator": "Модератор",
    "control": "Контрол"
}

admin_roles = [1211017017646125077, 1074806498716299365, 1074806498716299365, 1224063944956711114]

class WarningModal(Modal):
    def __init__(self, title, action, role, member):
        super().__init__(title=title)
        self.action = action
        self.role = role
        self.member = member
        self.add_item(InputText(label="Причина", placeholder="Введите причину"))

    async def callback(self, interaction: discord.Interaction):
        reason = self.children[0].value

        cfg_find = cfg.cfg.find_one({"server.server_id": interaction.guild.id})
        LOGCHANNEL = cfg_find['log_channels']['mod_channel']

        logchannel = await bot.fetch_channel(LOGCHANNEL)  
        if self.action in ["warn", "pred"]:
            
            db[self.role].update_one({"member_id": self.member.id, "server_id": interaction.guild.id}, {"$inc": {f"warnings.{self.action}s": 1}})
            embed = discord.Embed(title=f'Выдан: {self.action}',color=discord.Color(0x2f3136))
            embed.add_field(name="> Участник:", value=f"* {self.member.mention}\n* ID: {self.member.id}",inline=True)
            embed.add_field(name="> Автор:", value=f"* {interaction.user.mention}\n* ID: {interaction.user.id}", inline=True)
            embed.add_field(name='', value=f'Выдан **{self.action}** участнику стаффа {self.member.mention} по причине:\n```{reason}```', inline=False)

            embed.set_thumbnail(url=self.member.avatar.url)


            

        elif self.action in ["unwarn", "unpred"]:
            if self.action == "warn" or "unwarn":
                action = "Выговор"
            elif self.action == "pred" or "unpred":
                action = "Предупреждение"
            db[self.role].update_one({"member_id": self.member.id, "server_id": interaction.guild.id}, {"$inc": {f"warnings.{self.action[2:]}s": -1}})
            embed = discord.Embed(title=f'Снятие: {self.action}',color=discord.Color(0x2f3136))
            embed.add_field(name="> Участник:", value=f"* {self.member.mention}\n* ID: {self.member.id}",inline=True)
            embed.add_field(name="> Автор:", value=f"* {interaction.user.mention}\n* ID: {interaction.user.id}", inline=True)
            embed.add_field(name='', value=f'Снят **{self.action}** участнику стаффа {self.member.mention} по причине:\n```{reason}```', inline=False)

            embed.set_thumbnail(url=self.member.avatar.url)

            
        await interaction.response.edit_message(embed=embed, view = None)
        await logchannel.send(embed= embed, view = None)
        
        

class Staff(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="стафф_профиль", description="Просмотреть профиль стаффа")
    @proverka_staff()
    async def staff_profile(self, ctx: discord.ApplicationContext, member: discord.Member = None):
        if member is None:
            member = ctx.author

        staff_roles = [role for role in roles.keys() if discord.utils.get(member.roles, id=roles[role])]
        if not staff_roles:
            await ctx.respond("У пользователя нет стафф ролей.", ephemeral=True)
            return

        if len(staff_roles) == 1:
            await self.show_profile_2(ctx, member, staff_roles[0])
        else:
            await self.show_role_selection(ctx, member, staff_roles)

    async def show_role_selection(self, ctx: discord.ApplicationContext, member: discord.Member, staff_roles):
        options = [
            discord.SelectOption(label=role_names[role], value=role) for role in staff_roles
        ]

        select = Select(
            placeholder="Выберите роль для просмотра профиля",
            options=options
        )

        async def select_callback(interaction: discord.Interaction):
            selected_role = select.values[0]
            await self.show_profile(ctx,interaction, member, selected_role)

        select.callback = select_callback
        view = View()
        view.add_item(select)

        await ctx.respond(f"У {member.mention} несколько стафф ролей. Выберите одну для просмотра профиля:", view=view, ephemeral=True)

    async def show_profile(self,ctx, interaction, member, role):
        profile = db[role].find_one({"member_id": member.id, "server_id": interaction.guild.id})
        if not profile:
            await interaction.respond(f"Профиль для роли {role_names[role]} не найден.", ephemeral=True)
            return

        embed = discord.Embed(title=f'Профиль пользователя {member.display_name}',color=discord.Color(0x2f3136))
        embed.set_thumbnail(url=member.avatar.url)
        embed.add_field(
            name='',
            value=f"> **Информация о пользователе**\n"
                  f"* **Тег:** {member.mention}\n"
                  f"* **ID:** {member.id}\n"
                  f"* **Дата добавления:** {profile['date_added']}",
            inline=False
        )

        if role in ["moderator", "control"]:
            embed.add_field(
                name='',
                value=f"> **Статистика**\n"
                      f"* **Муты:** {profile['stats'].get('mutes', 'N/A')}\n"
                      f"* **Преды:** {profile['stats'].get('preds', 'N/A')}\n"
                      f"* **Варны:** {profile['stats'].get('warns', 'N/A')}\n"
                      f"* **Баны:** {profile['stats'].get('bans', 'N/A')}\n",
                inline=True
            )

        if role == "support":
            total_score = profile['stats'].get('score', 0)
            total_count = profile['stats'].get('scorecount', 0)
            average_score = total_score / total_count if total_count > 0 else 'N/A'
 
            embed.add_field(
                name='',
                value=f"> **Статистика**\n"
                    f"* **Верифицировано:** {profile['stats'].get('verifes', 'N/A')}\n"
                    f"* **Недопусков:** {profile['stats'].get('nones', 'N/A')}\n"
                    f"* **Средняя оценка:** {average_score}\n"
                    f"* **Количество оценок:** {total_count}\n",
                inline=True
            )

        embed.add_field(
            name='',
            value=f"> **Нарушения**\n"
                  f"* **Предупреждения:** {profile['warnings'].get('preds', 'N/A')}\n"
                  f"* **Выговоры:** {profile['warnings'].get('warns', 'N/A')}\n",
            inline=True
        )

        view = View()
        online_button = Button(label="Просмотреть онлайн", style=discord.ButtonStyle.primary)

        async def online_callback(interaction: discord.Interaction):
            if interaction.user == ctx.author:
                await self.show_online(interaction, profile)

        online_button.callback = online_callback
        view.add_item(online_button)

        # Добавление кнопок для администраторов, кураторов и мастеров
        if any(role.id in admin_roles for role in interaction.user.roles):
            warn_button = Button(label="Выдать предупреждение", style=discord.ButtonStyle.danger, row = 2)
            unwarn_button = Button(label="Снять предупреждение", style=discord.ButtonStyle.secondary, row = 2)
            pred_button = Button(label="Выдать выговор", style=discord.ButtonStyle.danger, row = 3)
            unpred_button = Button(label="Снять выговор", style=discord.ButtonStyle.secondary, row = 3)

            async def warn_callback(interaction: discord.Interaction):
                if interaction.user == ctx.author:
                    modal = WarningModal("Выдать предупреждение", "pred", role, member)
                    await interaction.response.send_modal(modal)
                   

            async def unwarn_callback(interaction: discord.Interaction):
                if interaction.user == ctx.author:
                    if profile['warnings']['preds'] >= 1:
                        modal = WarningModal("Снять предупреждение", "unpred", role, member)
                        await interaction.response.send_modal(modal)
                    else:
                        await interaction.response.send_message("У данного пользователя нет предупреждений", ephemeral = True)

            async def pred_callback(interaction: discord.Interaction):
                if interaction.user == ctx.author:
                    modal = WarningModal("Выдать выговор", "warn", role, member)
                    await interaction.response.send_modal(modal)

            async def unpred_callback(interaction: discord.Interaction):
                if interaction.user == ctx.author:
                    if profile['warnings']['warns'] >= 1:
                        modal = WarningModal("Снять выговор", "unwarn", role, member)
                        await interaction.response.send_modal(modal)
                    else:
                        await interaction.response.send_message("У данного пользователя нет выговоров", ephemeral = True)

            warn_button.callback = warn_callback
            unwarn_button.callback = unwarn_callback
            pred_button.callback = pred_callback
            unpred_button.callback = unpred_callback

            view.add_item(warn_button)
            view.add_item(unwarn_button)
            view.add_item(pred_button)
            view.add_item(unpred_button)

        await interaction.respond(embed=embed, view=view)

    async def show_profile_2(self,ctx, member, role):
        profile = db[role].find_one({"member_id": member.id, "server_id": ctx.guild.id})
        if not profile:
            await ctx.respond(f"Профиль для роли {role_names[role]} не найден.", ephemeral=True)
            return

        embed = discord.Embed(title=f'Профиль пользователя {member.display_name}',color=discord.Color(0x2f3136))
        embed.set_thumbnail(url=member.avatar.url)
        embed.add_field(
            name='',
            value=f"> **Информация о пользователе**\n"
                  f"* **Тег:** {member.mention}\n"
                  f"* **ID:** {member.id}\n"
                  f"* **Дата добавления:** {profile['date_added']}",
            inline=False
        )

        if role in ["moderator", "control"]:
            embed.add_field(
                name='',
                value=f"> **Статистика**\n"
                      f"* **Муты:** {profile['stats'].get('mutes', 'N/A')}\n"
                      f"* **Преды:** {profile['stats'].get('preds', 'N/A')}\n"
                      f"* **Варны:** {profile['stats'].get('warns', 'N/A')}\n"
                      f"* **Баны:** {profile['stats'].get('bans', 'N/A')}\n",
                inline=True
            )

        if role == "support":
            total_score = profile['stats'].get('score', 0)
            total_count = profile['stats'].get('scorecount', 0)
            average_score = total_score / total_count if total_count > 0 else 'N/A'
            print("1111")
 
            embed.add_field(
                name='',
                value=f"> **Статистика**\n"
                    f"* **Верифицировано:** {profile['stats'].get('verifes', 'N/A')}\n"
                    f"* **Недопусков:** {profile['stats'].get('nones', 'N/A')}\n"
                    f"* **Средняя оценка:** {average_score}\n"
                    f"* **Количество оценок:** {total_count}\n",
                inline=True
            )

        embed.add_field(
            name='',
            value=f"> **Нарушения**\n"
                  f"* **Предупреждения:** {profile['warnings'].get('preds', 'N/A')}\n"
                  f"* **Выговоры:** {profile['warnings'].get('warns', 'N/A')}\n",
            inline=True
        )

        view = View()
        online_button = Button(label="Просмотреть онлайн", style=discord.ButtonStyle.primary)

        async def online_callback(interaction: discord.Interaction):
            if interaction.user == ctx.author:
                await self.show_online(interaction, profile)

        online_button.callback = online_callback
        view.add_item(online_button)

        # Добавление кнопок для администраторов, кураторов и мастеров
        if any(role.id in admin_roles for role in ctx.author.roles):
            warn_button = Button(label="Выдать предупреждение", style=discord.ButtonStyle.danger, row = 2)
            unwarn_button = Button(label="Снять предупреждение", style=discord.ButtonStyle.secondary, row = 2)
            pred_button = Button(label="Выдать выговор", style=discord.ButtonStyle.danger, row = 3)
            unpred_button = Button(label="Снять выговор", style=discord.ButtonStyle.secondary, row = 3)

            async def warn_callback(interaction: discord.Interaction):
                if interaction.user == ctx.author:
                    modal = WarningModal("Выдать предупреждение", "pred", role, member)
                    await interaction.response.send_modal(modal)
                   

            async def unwarn_callback(interaction: discord.Interaction):
                if interaction.user == ctx.author:
                    if profile['warnings']['preds'] >= 1:
                        modal = WarningModal("Снять предупреждение", "unpred", role, member)
                        await interaction.response.send_modal(modal)
                    else:
                        await interaction.response.send_message("У данного пользователя нет предупреждений", ephemeral = True)

            async def pred_callback(interaction: discord.Interaction):
                if interaction.user == ctx.author:
                    modal = WarningModal("Выдать выговор", "warn", role, member)
                    await interaction.response.send_modal(modal)

            async def unpred_callback(interaction: discord.Interaction):
                if interaction.user == ctx.author:
                    if profile['warnings']['warns'] >= 1:
                        modal = WarningModal("Снять выговор", "unwarn", role, member)
                        await interaction.response.send_modal(modal)
                    else:
                        await interaction.response.send_message("У данного пользователя нет выговоров", ephemeral = True)

            warn_button.callback = warn_callback
            unwarn_button.callback = unwarn_callback
            pred_button.callback = pred_callback
            unpred_button.callback = unpred_callback

            view.add_item(warn_button)
            view.add_item(unwarn_button)
            view.add_item(pred_button)
            view.add_item(unpred_button)

        await ctx.respond(embed=embed, view=view)

    async def show_online(self, interaction, profile):
        embed = discord.Embed(title="Онлайн по дням",color=discord.Color(0x2f3136))
        embed.set_thumbnail(url=interaction.user.avatar.url)
        embed.add_field(
            name='',
            value=f"> **Онлайн**\n"
                  f"* **Понедельник:** {profile['online']['mon']} минут\n"
                  f"* **Вторник:** {profile['online']['tue']} минут\n"
                  f"* **Среда:** {profile['online']['wed']} минут\n"
                  f"* **Четверг:** {profile['online']['thu']} минут\n"
                  f"* **Пятница:** {profile['online']['fri']} минут\n"
                  f"* **Суббота:** {profile['online']['sat']} минут\n"
                  f"* **Воскресенье:** {profile['online']['sun']} минут\n",
            inline=False
        )
        await interaction.respond(embed=embed, ephemeral=True)

    @commands.slash_command(name="new_staff", description="Добавить нового пользователя в стафф")
    
    @proverka_dev()
    async def new_staff(self, ctx: discord.ApplicationContext, user: discord.Member, role: Option(str, "Выберите роль", choices=role_names.values()), main_time: Option(str, "Выберите прайм-тайм", choices="Утро, День, Вечер, Ночь")):
        selected_role = None
        for key, value in role_names.items():
            if value == role:
                selected_role = key
                break

        if selected_role is None:
            await ctx.respond("Неверная роль.", ephemeral=True)
            return

        embed = discord.Embed(
            title="Подтверждение добавления в стафф",
            description=f"Вы хотите добавить {user.mention} на роль {role}?",
            color=discord.Color(0x2f3136)
        )
        embed.set_footer(text="Подтвердите или отмените действие")

        view = View()
        confirm_button = Button(label="Подтвердить", style=discord.ButtonStyle.success)
        cancel_button = Button(label="Отменить", style=discord.ButtonStyle.danger)

        async def confirm_callback(interaction: discord.Interaction):
            if interaction.user == ctx.author:
                await self.add_staff_to_db(interaction, user, selected_role, main_time)
                await interaction.message.delete()

        async def cancel_callback(interaction: discord.Interaction):
            if interaction.user == ctx.author:
                await interaction.response.send_message("Добавление отменено.", ephemeral=True)
                await interaction.message.delete()

        confirm_button.callback = confirm_callback
        cancel_button.callback = cancel_callback

        view.add_item(confirm_button)
        view.add_item(cancel_button)

        await ctx.respond(embed=embed, view=view)

    async def add_staff_to_db(self, interaction: discord.Interaction, user: discord.Member, role: str,main_time:str):
        server_id = interaction.guild.id
        user_id = user.id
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
            "main_time": main_time
        }
        staff_role = interaction.guild.get_role(1211021715958800434)
        if role in ["moderator", "control"]:
            staff_data["stats"].update({"mutes": 0, "preds": 0, "warns": 0, "bans": 0})
            specific_role = interaction.guild.get_role(roles[role])
            db[role].insert_one(staff_data)
            await user.add_roles(specific_role)
            if staff_role not in user.roles:
                await user.add_roles(staff_role)

        elif role == "support":
            staff_data["stats"].update({"verifes": 0, "nones": 0, "score": 0, "scorecount": 0})
            specific_role = interaction.guild.get_role(roles[role])
            db.support.insert_one(staff_data)
            await user.add_roles(specific_role)
            if staff_role not in user.roles:
                await user.add_roles(staff_role)

        else:
            specific_role = interaction.guild.get_role(roles[role])
            db[role].insert_one(staff_data)
            await user.add_roles(specific_role)
            if staff_role not in user.roles:
                await user.add_roles(staff_role)

        await interaction.response.send_message(f"{user.mention} успешно добавлен в персонал на роль {role_names[role]}.", ephemeral=True)

    @commands.slash_command(name="remove_staff", description="Удалить пользователя из стаффа")
    @proverka_dev()
    async def remove_staff(self, ctx: discord.ApplicationContext, user: discord.Member, role: Option(str, "Выберите роль", choices=role_names.values())):
        selected_role = None
        for key, value in role_names.items():
            if value == role:
                selected_role = key
                break

        if selected_role is None:
            await ctx.respond("Неверная роль.", ephemeral=True)
            return

        # Проверка наличия роли у пользователя
        specific_role = ctx.guild.get_role(roles[selected_role])
        if specific_role not in user.roles:
            await ctx.respond(f"У пользователя {user.mention} нет роли {role}.", ephemeral=True)
            return

        
            

        embed = discord.Embed(
            title="Подтверждение удаления из стаффа",
            description=f"Вы хотите удалить {user.mention} с роли {role}?",
            color=discord.Color(0x2f3136)
        )

        # Проверка наличия пользователя в базе данных
        if not db[selected_role].find_one({"member_id": user.id, "server_id": ctx.guild.id}):
            embed.add_field(name='', value=f"Пользователь {user.mention} не найден в **базе данных** для роли **{role}**.\n* Производим пересчёт действия чтобы удалить пользователя без базы данных...")

        embed.set_footer(text="Подтвердите или отмените действие")

        view = View()
        confirm_button = Button(label="Подтвердить", style=discord.ButtonStyle.success)
        cancel_button = Button(label="Отменить", style=discord.ButtonStyle.danger)

        async def confirm_callback(interaction: discord.Interaction):
            if interaction.user == ctx.author:
                await self.remove_staff_from_db(interaction, user, selected_role)
                await interaction.message.delete()

        async def cancel_callback(interaction: discord.Interaction):
            if interaction.user == ctx.author:
                await interaction.response.send_message("Удаление отменено.", ephemeral=True)
                await interaction.message.delete()

        confirm_button.callback = confirm_callback
        cancel_button.callback = cancel_callback

        view.add_item(confirm_button)
        view.add_item(cancel_button)

        await ctx.respond(embed=embed, view=view)

    async def remove_staff_from_db(self, interaction: discord.Interaction, user: discord.Member, role: str):
        server_id = interaction.guild.id
        user_id = user.id

        # Удаление пользователя из базы данных
        db[role].delete_one({"member_id": user_id, "server_id": server_id})

        # Снятие роли
        specific_role = interaction.guild.get_role(roles[role])
        await user.remove_roles(specific_role)

        # Проверка наличия других стафф ролей
        has_other_staff_roles = any(role.id in roles.values() for role in user.roles)
        if not has_other_staff_roles:
            staff_role = interaction.guild.get_role(1211021715958800434)
            await user.remove_roles(staff_role)

        await interaction.response.send_message(f"{user.mention} успешно удален из персонала с роли {role_names[role]}.", ephemeral=True)

def setup(bot):
    bot.add_cog(Staff(bot))
