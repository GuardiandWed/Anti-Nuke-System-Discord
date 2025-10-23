import discord
from discord.ext import commands
from discord.ui import Button, View, Select, Modal, InputText
from discord.commands import Option
from datetime import datetime
from bot import *
class Report(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.report_data = {}

    @commands.slash_command(name="репорт", description="Подать репорт на пользователя")
    async def report(self, ctx: discord.ApplicationContext,
                     user: Option(discord.Member, "Выберите пользователя"),
                     report_type: Option(str, "Тип репорта", choices=["Войс", "Чат"]),
                     evidence: Option(str, "Есть ли у вас доказательства?", choices=["Да", "Нет"]),
                     description: Option(str, "Опишите проблему")):

        if ctx.author == user:
            await ctx.respond("Вы не можете подать жалобу на самого себя!")
            return
        await ctx.defer()
        await self.create_report(ctx, user, report_type, evidence, description)

    async def create_report(self, ctx, user, report_type, evidence, description):
        report_channel_id = 1270470245156655224 if report_type == "Войс" else 1270469983406788608
        report_channel = ctx.guild.get_channel(report_channel_id)

        time_now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')



        role_to_mention = ctx.guild.get_role(1211015652114956421) if report_type == "Войс" else ctx.guild.get_role(1262404716420136994)


        embed = discord.Embed(
            title=f"",
            description=(
                f"### Репорт на пользователя: {user.display_name}\n"
                f"**Тип репорта:** {report_type}\n"
            ),
            color=discord.Color(0x2f3136)
        )
        embed.add_field(
            name='',
            value=f'> **Отправитель**\n* {ctx.author.mention}\n* **ID:** {ctx.author.id}',
            inline=True
        )
        embed.add_field(
            name='',
            value=f'> **Получатель**\n* {user.mention}\n* **ID:** {user.id}',
            inline=True
        )
        embed.add_field(
            name='',
            value=f'> **Дополнительная информация:**\n* **Время:** {time_now}\n* **Доказательства:** {evidence}',
            inline=False
        )
        embed.add_field(
            name='',
            value=f'```{description}```',
            inline=False
        )

        embed.set_footer(text=f"Отправитель: {ctx.author.display_name}")

        take_button = Button(label="Взять на рассмотрение", style=discord.ButtonStyle.primary)
        take_button.callback = lambda interaction: self.take_report(interaction, ctx.author, user, embed, take_button)

        view = View(timeout = 10000000)
        view.add_item(take_button)

        message = await report_channel.send(content=f'{role_to_mention.mention}',embed=embed, view=view)
        self.report_data[message.id] = {
            "reporter": ctx.author,
            "reported_user": user,
            "description": description,
            "embed": embed
        }
        await ctx.send_followup("Ваш репорт был отправлен.")

    async def take_report(self, interaction, reporter, reported_user, embed, take_button):
        if interaction.message.id not in self.report_data:
            await interaction.response.send_message("Этот репорт уже был взят на рассмотрение.", ephemeral=True)
            return

        handler = interaction.user
        embed.set_footer(text=f"Взял на рассмотрение - {handler.display_name}")
        take_button.disabled = True

        await interaction.message.edit(embed=embed, view=None)
        await interaction.response.send_message("Вы взяли репорт на рассмотрение.", ephemeral=True)

        category = interaction.guild.get_channel(1270469741479460926)
        voice_channel = await category.create_voice_channel("🔐 ・Служебная")

        handler_embed = embed.copy()
        handler_embed.add_field(name="Действия", value="Используйте кнопки ниже для управления репортом.", inline=False)

        notify_reporter_button = Button(label="Упомянуть отправителя", style=discord.ButtonStyle.secondary, row = 1)
        notify_reporter_button.callback = lambda i: self.notify_user(i, reporter, "Пожалуйста, зайдите в один из голосовых каналов на сервере для разбора репорта который вы отправили.")

        notify_reported_user_button = Button(label="Упомянуть нарушителя", style=discord.ButtonStyle.secondary, row = 1)
        notify_reported_user_button.callback = lambda i: self.notify_user(i, reported_user, "Пожалуйста, зайдите в один из голосовых каналов на сервере для разбора репорта который на вас отправили.")

        move_reporter_button = Button(label="Переместить отправителя", style=discord.ButtonStyle.secondary, row = 2)
        move_reporter_button.callback = lambda i: self.move_user_to_channel(i, reporter, voice_channel)

        move_reported_user_button = Button(label="Переместить нарушителя", style=discord.ButtonStyle.secondary, row = 2)
        move_reported_user_button.callback = lambda i: self.move_user_to_channel(i, reported_user, voice_channel)

        finish_report_button = Button(label="Закончить репорт", style=discord.ButtonStyle.danger, row = 3)
        finish_report_button.callback = lambda i: self.finish_report(i, interaction.message, handler_embed, voice_channel)

        handler_view = View(timeout = 10000000)
        handler_view.add_item(notify_reporter_button)
        handler_view.add_item(notify_reported_user_button)
        handler_view.add_item(move_reporter_button)
        handler_view.add_item(move_reported_user_button)
        handler_view.add_item(finish_report_button)

        await handler.send(embed=handler_embed, view=handler_view)

    async def notify_user(self, interaction, user, message):
        try:
            await user.send(message)
            await interaction.response.send_message(f"Сообщение было отправлено {user.display_name}.", ephemeral=True)
        except:
            await interaction.response.send_message(f"Не удалось отправить сообщение {user.display_name}.", ephemeral=True)

    async def move_user_to_channel(self, interaction, user, channel):
        try:
            await user.move_to(channel)
            await interaction.response.send_message(f"{user.display_name} был перемещен в {channel.name}.", ephemeral=True)
        except:
            await interaction.response.send_message(f"Не удалось переместить {user.display_name}.", ephemeral=True)

    async def finish_report(self, interaction, message, embed, voice_channel):

        guild = self.bot.get_guild(1168316446670069841)
        log_channel = guild.get_channel(1270472261245079633)
        feedback_log_channel = guild.get_channel(1270472261245079633)  # Channel for feedback logs

        report_data = self.report_data.pop(message.id)
        description_report = report_data["description"]
        reporter = report_data["reporter"]
        reported_user = report_data["reported_user"]
        original_embed = report_data["embed"]

        resolved_embed = discord.Embed(
            title=f"",
            description=(
                f"### Репорт на пользователя: {reported_user.display_name}\n"
            ),
            color=discord.Color.green()
        )
        resolved_embed.add_field(
            name='',
            value=f'> **Отправитель**\n* {reporter.mention}\n* **ID:** {reporter.id}',
            inline=True
        )
        resolved_embed.add_field(
            name='',
            value=f'> **Получатель**\n* {reported_user.mention}\n* **ID:** {reported_user.id}',
            inline=True
        )
        resolved_embed.add_field(
            name='',
            value=f'```{description_report}```',
            inline=False
        )
        resolved_embed.set_footer(text=f"Решено: {interaction.user.display_name}")

        await log_channel.send(embed=resolved_embed)

        await message.delete()
        await voice_channel.delete()
        await interaction.response.edit_message(content="Репорт был завершен и все каналы удалены.", view=None)

        # Prompt the reporter for feedback
        await self.request_feedback(reporter, interaction.user)

    async def request_feedback(self, reporter, handler):
        # Step 1: Send an embed with rating buttons (1-5)
        feedback_embed = discord.Embed(
            title="Оставьте свой отзыв",
            description="Пожалуйста, оцените, как был обработан ваш репорт. Выберите оценку от 1 до 5.",
            color=discord.Color(0x2f3136)
        )
        
        feedback_embed.set_footer(text="Ваш отзыв поможет нам стать лучше!")

        # Create buttons for ratings (1-5)
        view = View(timeout=60)
        
        for i in range(1, 6):
            button = Button(label=str(i), style=discord.ButtonStyle.secondary)
            button.callback = self.create_rating_callback(reporter, handler, i)
            view.add_item(button)
        
        try:
            await reporter.send(embed=feedback_embed, view=view)
        except:
            await reporter.send("Не удалось отправить запрос на отзыв.", ephemeral=True)

    def create_rating_callback(self, reporter, handler, rating):
        async def rating_callback(interaction: discord.Interaction):
            if interaction.user == reporter:
                # Step 2: After selecting a rating, open a modal for text feedback
                class FeedbackModal(Modal):
                    def __init__(self):
                        super().__init__(title="Оставьте свой отзыв")
                        self.add_item(InputText(label="Отзыв", placeholder="Введите ваш отзыв"))

                    async def callback(self, modal_interaction: discord.Interaction):
                        text_feedback = self.children[0].value
                        await modal_interaction.response.edit_message(content="Спасибо за ваш отзыв!", embed=None, view=None)

                        feedback_embed = discord.Embed(
                            title="Оценка работы по репорту",
                            color=0x2f3136
                        )

                        feedback_embed.add_field(name='', value=f'> **Обработал репорт**\n* {handler.mention}\n* **ID:** {handler.id}', inline=True)

                        feedback_embed.add_field(name='', value=f'> **Отправитель репорта**\n* {reporter.mention}\n* **ID:** {reporter.id}', inline=True)

                        feedback_embed.add_field(name='', value=f'Пользователь {reporter.mention} поставил оценку **{rating}** по репорту обработанному {handler.mention} с отзывом:\n```{text_feedback}```', inline=False)

                        feedback_log_channel = bot.get_channel(1270472261245079633)
                        await feedback_log_channel.send(embed=feedback_embed)

                modal = FeedbackModal()
                await interaction.response.send_modal(modal)
        
        return rating_callback


def setup(bot):
    bot.add_cog(Report(bot))
