import discord
from discord.ext import commands
from discord.ui import Button, View, Modal, InputText, Select
from mongodbbase import *
from checks import *

class GroupModal(Modal):
    def __init__(self, title, label, placeholder, on_submit):
        super().__init__(title=title)
        self.on_submit = on_submit
        self.add_item(InputText(label=label, placeholder=placeholder))

    async def callback(self, interaction: discord.Interaction):
        await self.on_submit(interaction, self.children[0].value)

class AntiNuke(commands.Cog):
    def __init__(self, bot):
        self.bot: discord.Bot = bot
        self.main_message_id = None

    @commands.slash_command(name="antinuke", description="Управление антикрашем")
    @proverka_god()
    async def antinuke(self, ctx: discord.ApplicationContext):
        groups_collection = db['antinuke_groups']
        server_id = ctx.guild.id
        server_data = groups_collection.find_one({"server_id": server_id})

        if not server_data:
            groups_collection.insert_one({"server_id": server_id, "groups": []})
            server_data = {"server_id": server_id, "groups": []}

        groups = server_data.get("groups", [])
        embed = discord.Embed(title="Управление антикрашем", color=discord.Color.blue())

        if not groups:
            embed.description = "Список групп пуст. Создайте группы по кнопке снизу!"
        else:
            embed.description = "Текущие группы:\n" + "\n".join(f"- {group['name']} (ID: {group['id']})" for group in groups)

        view = View()

        if groups:
            select = Select(placeholder="Выберите группу", options=[discord.SelectOption(label=f"{group['name']} (ID: {group['id']})", value=group['id']) for group in groups])
            view.add_item(select)

            async def on_group_select(interaction: discord.Interaction):
                selected_group = select.values[0]
                await self.show_group_permissions(interaction, selected_group)

            select.callback = on_group_select

        add_button = Button(label="Добавить группу", style=discord.ButtonStyle.success)
        delete_button = Button(label="Удалить группу", style=discord.ButtonStyle.danger)

        async def add_group_callback(interaction: discord.Interaction):
            roles = [role for role in ctx.guild.roles if role != ctx.guild.default_role]
            roles_per_page = 25
            total_pages = (len(roles) + roles_per_page - 1) // roles_per_page

            current_page = 0

            async def update_role_view(interaction: discord.Interaction, page: int):
                start_index = page * roles_per_page
                end_index = start_index + roles_per_page
                role_options = [discord.SelectOption(label=f"{role.name} (ID: {role.id})", value=str(role.id)) for role in roles[start_index:end_index]]

                select_role = Select(placeholder="Выберите роль", options=role_options)

                async def on_select_role(interaction: discord.Interaction):
                    role_id = select_role.values[0]
                    role_name = discord.utils.get(ctx.guild.roles, id=int(role_id)).name
                    role = discord.utils.get(ctx.guild.roles, id=int(role_id))
                    if any(group['id'] == role.id for group in groups):
                        await interaction.response.send_message(f"Группа с ролью **{role_name} (ID: {role_id})** уже существует!", ephemeral=True)
                        return

                    new_group = {
                        "name": role_name,
                        "id": role_id,
                        "perm": {
                            "ban_members": False,
                            "unban_members": False,
                            "kick_members": False,
                            "create_roles": False,
                            "delete_roles": False,
                            "edit_roles": False,
                            "assign_roles": False,
                            "remove_roles": False,
                            "create_channels": False,
                            "delete_channels": False,
                            "edit_channels": False,
                            "update_guild": False,
                            "bot_addition": False  # New permission for adding bots
                        },
                        "security": {}
                    }

                    groups.append(new_group)
                    groups_collection.update_one({"server_id": server_id}, {"$set": {"groups": groups}})
                    await self.update_main_message(ctx, interaction)

                select_role.callback = on_select_role

                # Create navigation buttons
                prev_button = Button(label="Назад", style=discord.ButtonStyle.secondary, disabled=(page == 0))
                next_button = Button(label="Вперед", style=discord.ButtonStyle.secondary, disabled=(page >= total_pages - 1))

                async def prev_button_callback(interaction: discord.Interaction):
                    await update_role_view(interaction, page - 1)

                async def next_button_callback(interaction: discord.Interaction):
                    await update_role_view(interaction, page + 1)

                prev_button.callback = prev_button_callback
                next_button.callback = next_button_callback

                role_view = View()
                role_view.add_item(select_role)
                role_view.add_item(prev_button)
                role_view.add_item(next_button)

                await interaction.response.edit_message(content="Выберите роль для добавления в группу:", view=role_view)

            await update_role_view(interaction, current_page)

        async def delete_group_callback(interaction: discord.Interaction):
            nonlocal groups
            if not groups:
                await interaction.response.send_message("Групп для удаления не существует.", ephemeral=True)
                return

            select_delete = Select(placeholder="Выберите группу для удаления", options=[discord.SelectOption(label=f"{group['name']} (ID: {group['id']})", value=group['id']) for group in groups])

            async def on_select_delete(interaction: discord.Interaction):
                selected_group_id = select_delete.values[0]
                confirm_button = Button(label="Подтвердить", style=discord.ButtonStyle.danger)

                async def confirm_callback(confirm_interaction: discord.Interaction):
                    nonlocal groups
                    groups = [group for group in groups if group['id'] != selected_group_id]
                    groups_collection.update_one({"server_id": server_id}, {"$set": {"groups": groups}})
                    await self.update_main_message(ctx, confirm_interaction)

                confirm_button.callback = confirm_callback
                confirm_view = View()
                confirm_view.add_item(confirm_button)
                await interaction.response.edit_message(content=f"Вы уверены, что хотите удалить группу с ролью **ID: {selected_group_id}**?", view=confirm_view)

            select_delete.callback = on_select_delete
            delete_view = View()
            delete_view.add_item(select_delete)
            await interaction.response.send_message("Выберите группу для удаления:", view=delete_view, ephemeral=True)

        add_button.callback = add_group_callback
        delete_button.callback = delete_group_callback
        view.add_item(add_button)
        view.add_item(delete_button)

        message = await ctx.respond(content=None, embed=embed, view=view)
        self.main_message_id = (await message.original_response()).id

    async def show_group_permissions(self, interaction: discord.Interaction, group_id: str):
        groups_collection = db['antinuke_groups']
        server_id = interaction.guild.id
        server_data = groups_collection.find_one({"server_id": server_id})
        groups = server_data['groups']
        group = next((group for group in groups if group['id'] == group_id), None)

        if not group:
            await interaction.response.send_message("Группа не найдена.", ephemeral=True)
            return

        group_permissions = group['perm']

        


        embed = discord.Embed(title=f"Управление правами группы: {group['name']} (ID: {group['id']})", color=discord.Color.green())
        embed.description = "\n".join(f"- {self.get_action_name(action)}: {'Разрешено' if allowed else 'Запрещено'}" for action, allowed in group_permissions.items())

        add_permission_button = Button(label="Добавить разрешение", style=discord.ButtonStyle.success)
        remove_permission_button = Button(label="Убрать разрешение", style=discord.ButtonStyle.danger)
        countermeasures_button = Button(label="Противодействия", style=discord.ButtonStyle.primary)
        back_button = Button(label="Назад", style=discord.ButtonStyle.secondary)

        async def add_permission_callback(interaction: discord.Interaction):
            actions_to_add = [action for action, allowed in group_permissions.items() if not allowed]

            if not actions_to_add:
                await interaction.response.send_message("Все разрешения уже выданы.", ephemeral=True)
                return

            select_add = Select(placeholder="Выберите действие для разрешения", options=[discord.SelectOption(label=self.get_action_name(action), value=action) for action in actions_to_add] + [discord.SelectOption(label="Все", value="all")])

            async def on_select_add(interaction: discord.Interaction):
                selected_action = select_add.values[0]
                confirm_button = Button(label="Подтвердить", style=discord.ButtonStyle.success)

                async def confirm_callback(confirm_interaction: discord.Interaction):
                    if selected_action == "all":
                        for action in group_permissions:
                            group_permissions[action] = True
                    else:
                        group_permissions[selected_action] = True
                    groups_collection.update_one({"server_id": server_id}, {"$set": {"groups": groups}})
                    await self.update_main_message(confirm_interaction, confirm_interaction, group['name'])

                confirm_button.callback = confirm_callback
                confirm_view = View()
                confirm_view.add_item(confirm_button)
                await interaction.response.edit_message(content=f"Вы уверены, что хотите добавить разрешение на **{self.get_action_name(selected_action)}**?", view=confirm_view)

            select_add.callback = on_select_add
            add_view = View()
            add_view.add_item(select_add)
            await interaction.response.edit_message(content="Выберите действие для разрешения:", view=add_view)

        async def remove_permission_callback(interaction: discord.Interaction):
            actions_to_remove = [action for action, allowed in group_permissions.items() if allowed]

            if not actions_to_remove:
                await interaction.response.send_message("Нет разрешений для удаления.", ephemeral=True)
                return

            select_remove = Select(placeholder="Выберите действие для удаления", options=[discord.SelectOption(label=self.get_action_name(action), value=action) for action in actions_to_remove] + [discord.SelectOption(label="Все", value="all")])

            async def on_select_remove(interaction: discord.Interaction):
                selected_action = select_remove.values[0]
                confirm_button = Button(label="Подтвердить", style=discord.ButtonStyle.danger)

                async def confirm_callback(confirm_interaction: discord.Interaction):
                    if selected_action == "all":
                        for action in group_permissions:
                            group_permissions[action] = False
                    else:
                        group_permissions[selected_action] = False
                    groups_collection.update_one({"server_id": server_id}, {"$set": {"groups": groups}})
                    await self.update_main_message(confirm_interaction, confirm_interaction, group['name'])

                confirm_button.callback = confirm_callback
                confirm_view = View()
                confirm_view.add_item(confirm_button)
                await interaction.response.edit_message(content=f"Вы уверены, что хотите убрать разрешение на **{self.get_action_name(selected_action)}**?", view=confirm_view)

            select_remove.callback = on_select_remove
            remove_view = View()
            remove_view.add_item(select_remove)
            await interaction.response.edit_message(content="Выберите действие для удаления:", view=remove_view)

        async def countermeasures_callback(interaction: discord.Interaction):
            security = group.get("security", {})

            embed = discord.Embed(title=f"Противодействия для группы: {group['name']} (ID: {group['id']})", color=discord.Color.orange())
            embed.description = "\n".join(f"- {self.get_countermeasure_name(measure)}: {'Включено' if enabled else 'Выключено'}" for measure, enabled in security.items())

            add_countermeasure_button = Button(label="Добавить противодействие", style=discord.ButtonStyle.success)
            remove_countermeasure_button = Button(label="Убрать противодействие", style=discord.ButtonStyle.danger)
            back_button = Button(label="Назад", style=discord.ButtonStyle.secondary)

            async def add_countermeasure_callback(interaction: discord.Interaction):
                measures_to_add = [measure for measure in ["warning", "recovery", "ban"] if not security.get(measure)]

                if not measures_to_add:
                    await interaction.response.send_message("Все противодействия уже активированы.", ephemeral=True)
                    return

                select_add_measure = Select(placeholder="Выберите противодействие для активации", options=[discord.SelectOption(label=self.get_countermeasure_name(measure), value=measure) for measure in measures_to_add])

                async def on_select_measure_add(interaction: discord.Interaction):
                    selected_measure = select_add_measure.values[0]
                    confirm_button = Button(label="Подтвердить", style=discord.ButtonStyle.success)

                    async def confirm_callback(confirm_interaction: discord.Interaction):
                        security[selected_measure] = True
                        groups_collection.update_one({"server_id": server_id}, {"$set": {"groups": groups}})
                        await self.update_main_message(confirm_interaction, confirm_interaction, group['name'])

                    confirm_button.callback = confirm_callback
                    confirm_view = View()
                    confirm_view.add_item(confirm_button)
                    await interaction.response.edit_message(content=f"Вы уверены, что хотите добавить противодействие **{self.get_countermeasure_name(selected_measure)}**?", view=confirm_view)

                select_add_measure.callback = on_select_measure_add
                add_measure_view = View()
                add_measure_view.add_item(select_add_measure)
                await interaction.response.edit_message(content="Выберите противодействие для активации:", view=add_measure_view)

            async def remove_countermeasure_callback(interaction: discord.Interaction):
                measures_to_remove = [measure for measure in security if security.get(measure)]

                if not measures_to_remove:
                    await interaction.response.send_message("Нет активных противодействий для удаления.", ephemeral=True)
                    return

                select_remove_measure = Select(placeholder="Выберите противодействие для деактивации", options=[discord.SelectOption(label=self.get_countermeasure_name(measure), value=measure) for measure in measures_to_remove])

                async def on_select_measure_remove(interaction: discord.Interaction):
                    selected_measure = select_remove_measure.values[0]
                    confirm_button = Button(label="Подтвердить", style=discord.ButtonStyle.danger)

                    async def confirm_callback(confirm_interaction: discord.Interaction):
                        security[selected_measure] = False
                        groups_collection.update_one({"server_id": server_id}, {"$set": {"groups": groups}})
                        await self.update_main_message(confirm_interaction, confirm_interaction, group['name'])

                    confirm_button.callback = confirm_callback
                    confirm_view = View()
                    confirm_view.add_item(confirm_button)
                    await interaction.response.edit_message(content=f"Вы уверены, что хотите убрать противодействие **{self.get_countermeasure_name(selected_measure)}**?", view=confirm_view)

                select_remove_measure.callback = on_select_measure_remove
                remove_measure_view = View()
                remove_measure_view.add_item(select_remove_measure)
                await interaction.response.edit_message(content="Выберите противодействие для деактивации:", view=remove_measure_view)

            async def back_callback(interaction: discord.Interaction):
                await self.show_group_permissions(interaction, group['id'])

            add_countermeasure_button.callback = add_countermeasure_callback
            remove_countermeasure_button.callback = remove_countermeasure_callback
            back_button.callback = back_callback

            countermeasure_view = View()
            countermeasure_view.add_item(add_countermeasure_button)
            countermeasure_view.add_item(remove_countermeasure_button)
            countermeasure_view.add_item(back_button)

            await interaction.response.edit_message(embed=embed, view=countermeasure_view)

        async def back_callback(interaction: discord.Interaction):
            await self.update_main_message(interaction, interaction)

        add_permission_button.callback = add_permission_callback
        remove_permission_button.callback = remove_permission_callback
        countermeasures_button.callback = countermeasures_callback
        back_button.callback = back_callback

        view = View()
        view.add_item(add_permission_button)
        view.add_item(remove_permission_button)
        view.add_item(countermeasures_button)
        view.add_item(back_button)

        await interaction.response.edit_message(content=None, embed=embed, view=view)

    async def update_main_message(self, ctx_or_interaction, interaction, group_name=None):
        groups_collection = db['antinuke_groups']
        server_id = ctx_or_interaction.guild.id if isinstance(ctx_or_interaction, discord.ApplicationContext) else ctx_or_interaction.guild.id
        server_data = groups_collection.find_one({"server_id": server_id})
        groups = server_data.get("groups", [])

        embed = discord.Embed(title="Управление антикрашем", color=discord.Color.blue())

        if not groups:
            embed.description = "Список групп пуст. Создайте группы по кнопке снизу!"
        else:
            embed.description = "Текущие группы:\n" + "\n".join(f"- {group['name']} (ID: {group['id']})" for group in groups)

        view = View()

        if groups:
            select = Select(placeholder="Выберите группу", options=[discord.SelectOption(label=f"{group['name']} (ID: {group['id']})", value=group['id']) for group in groups])
            view.add_item(select)

            async def on_group_select(interaction: discord.Interaction):
                selected_group = select.values[0]
                await self.show_group_permissions(interaction, selected_group)

            select.callback = on_group_select

        add_button = Button(label="Добавить группу", style=discord.ButtonStyle.success)
        delete_button = Button(label="Удалить группу", style=discord.ButtonStyle.danger)

        add_button.callback = await self.antinuke(ctx_or_interaction) if isinstance(ctx_or_interaction, discord.ApplicationContext) else add_button.callback
        delete_button.callback = await self.antinuke(ctx_or_interaction) if isinstance(ctx_or_interaction, discord.ApplicationContext) else delete_button.callback

        view.add_item(add_button)
        view.add_item(delete_button)

        await interaction.response.edit_message(content=None, embed=embed, view=view)

    def get_action_name(self, action):
        action_names = {
            "ban_members": "Бан участников",
            "unban_members": "Разбан участников",
            "kick_members": "Кик участников",
            "create_roles": "Создание ролей",
            "delete_roles": "Удаление ролей",
            "edit_roles": "Изменение ролей",
            "assign_roles": "Выдача ролей",  # New permission
            "remove_roles": "Снятие ролей",  # New permission
            "create_channels": "Создание каналов",
            "delete_channels": "Удаление каналов",
            "edit_channels": "Изменение каналов",
            "update_guild": "Обновление сервера",
            "bot_addition": "Добавление ботов"  # New permission
        }
        return action_names.get(action, action)

    def get_countermeasure_name(self, measure):
        measure_names = {
            "warning": "Предупреждение",
            "recovery": "Восстановление",
            "ban": "Бан"
        }
        return measure_names.get(measure, measure)

def setup(bot):
    bot.add_cog(AntiNuke(bot))
