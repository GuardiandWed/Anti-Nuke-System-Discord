import discord
from discord.ext import commands
import datetime
from mongodbbase import db

LOG_CHANNEL_CHANNELS= 1271760581833130005
LOG_CHANNEL_GUILD = 1271760493408817172
LOG_CHANNEL_ROLES = 1271760630893908089
LOG_CHANNEL_MEMBERS = 1271762684131409943
class LoggerCog2(commands.Cog):
    def __init__(self, bot):
        self.bot: discord.Bot = bot

    def get_action_name(self, action):
        action_names = {
            "ban_members": "Бан участников",
            "unban_members": "Разбан участников",
            "kick_members": "Кик участников",
            "create_roles": "Создание ролей",
            "delete_roles": "Удаление ролей",
            "edit_roles": "Изменение ролей",
            "create_channels": "Создание каналов",
            "delete_channels": "Удаление каналов",
            "edit_channels": "Изменение каналов",
            "update_guild": "Обновление сервера",
            "assign_roles": "Выдача роли",
            "remove_roles": "Снятие роли",
            "bot_added": "Добавление бота на сервер"
        }
        return action_names.get(action, action)

    def get_countermeasure_name(self, measure):
        measure_names = {
            "warning": "Предупреждение",
            "recovery": "Восстановление",
            "ban": "Бан"
        }
        return measure_names.get(measure, measure)

    def create_log_embed(self, action, member, description=None, countermeasure=None, warnings=None):
        translated_action = self.get_action_name(action)
        embed = discord.Embed(title="Логи", description=f"### {translated_action}")
        embed.add_field(
            name="> Информация",
            value=f"* {member.mention}\n* ID: {member.id}\n* Время: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC",
            inline=False
        )
        if description:
            embed.add_field(name="Описание", value=self.translate_description(description, action), inline=False)
        if countermeasure:
            translated_countermeasure = self.get_countermeasure_name(countermeasure)
            embed.add_field(name="Противодействие", value=f"```{translated_countermeasure}```", inline=False)
        if warnings is not None:
            embed.add_field(name="Предупреждений", value=f"```{warnings}/10```", inline=False)
        return embed

    def translate_description(self, description, action):
        if action in ["create_channels", "delete_channels"]:
            return f"```Название канала: {description.get('channel_name', 'Неизвестно')}```"
        elif action in ["create_roles", "delete_roles"]:
            return f"```Название роли: {description.get('role_name', 'Неизвестно')}```"
        elif action in ["ban_members", "unban_members"]:
            return f"```Пользователь: {description.get('banned_user' if action == 'ban_members' else 'unbanned_user', 'Неизвестно')}```"
        elif action in ["assign_roles", "remove_roles"]:
            return f"```Роль: {description.get('role_name', 'Неизвестно')}```"
        elif action == "update_guild":
            return f"```Название сервера: {description.get('before_name', 'Неизвестно')} -> {description.get('after_name', 'Неизвестно')}```"
        elif action == "bot_added":
            return f"```Бот: {description.get('bot_name', 'Неизвестно')}```"
        return str(description)

    async def check_permissions(self, member, action):
        groups_collection = db['antinuke_groups']

        # Sort roles by their position (highest role first)
        sorted_roles = sorted(member.roles, key=lambda role: role.position, reverse=True)
        role_ids = [str(role.id) for role in sorted_roles if role != member.guild.default_role]
        server_id = member.guild.id

        server_data = groups_collection.find_one({"server_id": server_id})
        if not server_data:
            return False, None
        

        for role_id in role_ids:
            for group in server_data.get('groups', []):
                if group['id'] == role_id:
                    if group['perm'][action] == False:
                        return True, group.get("security", {})
                    else:
                        return False, None

        return False, None

    async def handle_countermeasure(self, member, action, countermeasure, log_channel, description):
        users_collection = db['antinuke_users']
        user_data = users_collection.find_one({"user_id": member.id, "server_id": member.guild.id})

        if not user_data:
            user_data = {"user_id": member.id, "server_id": member.guild.id, "warnings": 0}
            users_collection.insert_one(user_data)

        countermeasures = []
        warnings = user_data.get("warnings", 0)

        if "warning" in countermeasure:
            warnings += 1
            countermeasures.append("warning")
            if warnings >= 10:
                await member.ban(reason="Достигнуто 10 предупреждений.")
                countermeasures.append("ban")
            else:
                users_collection.update_one({"user_id": member.id, "server_id": member.guild.id}, {"$set": {"warnings": warnings}})

        if "recovery" in countermeasure:
            if action == "delete_channels":
                await self.recover_channel(member.guild, description.get("channel_data"))
            elif action == "remove_roles":
                print(f"РОЛЬ УДАЛЕНА!\n\n{member} | {action} | {countermeasure}")
                await self.recover_role(member.guild, description.get("role_data"))
            elif action == "update_guild":
                await self.recover_guild(member.guild, description)
            elif action == "bot_added":
                await self.remove_bot_and_ban(member.guild, member)
            countermeasures.append("recovery")

        embed = self.create_log_embed(action, member, description, countermeasures, warnings if "warning" in countermeasures else None)
        await log_channel.send(embed=embed)

    async def recover_channel(self, guild, channel_data):
        category = discord.utils.get(guild.categories, id=channel_data.get("category_id"))
        
        # Check if the channel is a text or voice channel and create it accordingly
        if channel_data.get("type") == "text":
            new_channel = await guild.create_text_channel(
                name=channel_data.get("name"),
                category=category,
                position=channel_data.get("position"),
                overwrites=channel_data.get("overwrites")
            )
        elif channel_data.get("type") == "voice":
            new_channel = await guild.create_voice_channel(
                name=channel_data.get("name"),
                category=category,
                position=channel_data.get("position"),
                overwrites=channel_data.get("overwrites"),
                user_limit=channel_data.get("user_limit", 0),  
                bitrate=channel_data.get("bitrate", 64000)  
            )
        
        return new_channel

    async def recover_role(self, guild, role_data):
        new_role = await guild.create_role(
            name=role_data.get("name"),
            permissions=discord.Permissions(role_data.get("permissions")),
            color=discord.Color(role_data.get("color")),
            hoist=role_data.get("hoist", False),
            mentionable=role_data.get("mentionable", False)
        )

        # Adjust the role's position
        if role_data.get("position") is not None:
            try:
                await new_role.edit(position=role_data.get("position"))
            except discord.HTTPException:
                pass  # Handle any exceptions that may arise from trying to set the position

        return new_role

    async def recover_guild(self, guild, guild_data):
        await guild.edit(name=guild_data.get("before_name"))

    async def remove_bot_and_ban(self, guild, member):
        bot_to_remove = guild.get_member(self.bot.user.id)
        if bot_to_remove:
            await guild.kick(bot_to_remove)
        await member.ban(reason="Добавление бота без разрешения")

    @commands.Cog.listener()
    async def on_guild_channel_create(self, channel):
        log_channel = self.bot.get_channel(LOG_CHANNEL_CHANNELS)
        logs = await channel.guild.audit_logs(limit=1, action=discord.AuditLogAction.channel_create).flatten()
        if logs:
            log_entry = logs[0]
            creator = log_entry.user

            has_permission, countermeasure = await self.check_permissions(creator, "create_channels")

            if has_permission and countermeasure:
                await self.handle_countermeasure(creator, "create_channels", countermeasure, log_channel, {"channel_name": channel.name})
                await channel.delete()  # Remove the channel if unauthorized
            else:
                action = "Категория была создана" if isinstance(channel, discord.CategoryChannel) else "Канал был создан"
                embed = self.create_log_embed(action, creator)
                embed.add_field(name="Канал", value=channel.name, inline=False)
                await log_channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_guild_channel_delete(self, channel):
        log_channel = self.bot.get_channel(LOG_CHANNEL_CHANNELS)
        logs = await channel.guild.audit_logs(limit=1, action=discord.AuditLogAction.channel_delete).flatten()
        
        if logs:
            log_entry = logs[0]
            deleter = log_entry.user

            has_permission, countermeasure = await self.check_permissions(deleter, "delete_channels")

            if has_permission and countermeasure:
                channel_data = {
                    "name": channel.name,
                    "category_id": channel.category.id if channel.category else None,
                    "position": channel.position,
                    "overwrites": dict(channel.overwrites),
                    "type": "text" if isinstance(channel, discord.TextChannel) else "voice",
                }
                if isinstance(channel, discord.VoiceChannel):
                    channel_data["user_limit"] = channel.user_limit
                    channel_data["bitrate"] = channel.bitrate

                await self.handle_countermeasure(deleter, "delete_channels", countermeasure, log_channel, {"channel_data": channel_data})
            else:
                embed = self.create_log_embed("Канал был удален", deleter)
                await log_channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_guild_role_create(self, role):
        log_channel = self.bot.get_channel(LOG_CHANNEL_ROLES)
        logs = await role.guild.audit_logs(limit=1, action=discord.AuditLogAction.role_create).flatten()
        if logs:
            log_entry = logs[0]
            creator = log_entry.user

            has_permission, countermeasure = await self.check_permissions(creator, "create_roles")

            if has_permission and countermeasure:
                await self.handle_countermeasure(creator, "create_roles", countermeasure, log_channel, {"role_name": role.name})
                await role.delete()  
            else:
                embed = self.create_log_embed("Роль была создана", creator)
                embed.add_field(name="Роль", value=role.name, inline=False)
                await log_channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_guild_role_delete(self, role):
        log_channel = self.bot.get_channel(LOG_CHANNEL_ROLES)
        logs = await role.guild.audit_logs(limit=1, action=discord.AuditLogAction.role_delete).flatten()
        if logs:
            log_entry = logs[0]
            deleter = log_entry.user

            has_permission, countermeasure = await self.check_permissions(deleter, "delete_roles")

            if has_permission and countermeasure:
                role_data = {
                    "name": role.name,
                    "permissions": role.permissions.value,
                    "color": role.color.value,
                    "hoist": role.hoist,
                    "mentionable": role.mentionable,
                    "position": role.position  # Capture the role's position
                }
                await self.handle_countermeasure(deleter, "delete_roles", countermeasure, log_channel, {"role_data": role_data})
                await log_channel.send(embed=self.create_log_embed("Роль была восстановлена", deleter))
            else:
                embed = self.create_log_embed("Роль была удалена", deleter)
                await log_channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_member_ban(self, guild, member):
        log_channel = self.bot.get_channel(LOG_CHANNEL_MEMBERS)
        logs = await guild.audit_logs(limit=1, action=discord.AuditLogAction.ban).flatten()
        if logs:
            log_entry = logs[0]
            banner = log_entry.user

            has_permission, countermeasure = await self.check_permissions(banner, "ban_members")

            if has_permission and countermeasure:
                await self.handle_countermeasure(banner, "ban_members", countermeasure, log_channel, {"banned_user": member.name})
            else:
                embed = self.create_log_embed("Пользователь был забанен", banner)
                await log_channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_member_unban(self, guild, member):
        log_channel = self.bot.get_channel(LOG_CHANNEL_MEMBERS)
        logs = await guild.audit_logs(limit=1, action=discord.AuditLogAction.unban).flatten()
        if logs:
            log_entry = logs[0]
            unbanner = log_entry.user

            has_permission, countermeasure = await self.check_permissions(unbanner, "unban_members")

            if has_permission and countermeasure:
                await self.handle_countermeasure(unbanner, "unban_members", countermeasure, log_channel, {"unbanned_user": member.name})
            else:
                embed = self.create_log_embed("Пользователь был разбанен", unbanner)
                await log_channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_guild_update(self, before, after):
        log_channel = self.bot.get_channel(LOG_CHANNEL_GUILD)
        logs = await after.audit_logs(limit=1, action=discord.AuditLogAction.guild_update).flatten()
        if logs:
            log_entry = logs[0]
            updater = log_entry.user

            has_permission, countermeasure = await self.check_permissions(updater, "update_guild")

            if has_permission and countermeasure:
                await self.handle_countermeasure(updater, "update_guild", countermeasure, log_channel, {"before_name": before.name, "after_name": after.name})
                await after.edit(name=before.name)  # Revert the change
            else:
                embed = self.create_log_embed("Сервер был обновлен", updater)
                await log_channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_member_update(self, before, after):
        if before.roles != after.roles:
            log_channel = self.bot.get_channel(LOG_CHANNEL_MEMBERS)
            removed_roles = set(before.roles) - set(after.roles)
            added_roles = set(after.roles) - set(before.roles)
            logs = await after.guild.audit_logs(limit=1).flatten()

            if logs:
                log_entry = logs[0]
                modifier = log_entry.user

                if removed_roles:
                    role = list(removed_roles)[0]
                    has_permission, countermeasure = await self.check_permissions(modifier, "remove_roles")

                    if has_permission and countermeasure:
                        role_data = {
                            "name": role.name,
                            "permissions": role.permissions.value,
                            "color": role.color.value,
                            "hoist": role.hoist,
                            "mentionable": role.mentionable
                        }
                        await self.handle_countermeasure(modifier, "remove_roles", countermeasure, log_channel, {"role_data": role_data})
                        await after.add_roles(role)  # Reassign the role if unauthorized
                    else:
                        embed = self.create_log_embed("Роль была снята", modifier, {"role_name": role.name})
                        await log_channel.send(embed=embed)

                if added_roles:
                    role = list(added_roles)[0]
                    has_permission, countermeasure = await self.check_permissions(modifier, "assign_roles")

                    if has_permission and countermeasure:
                        await self.handle_countermeasure(modifier, "assign_roles", countermeasure, log_channel, {"role_name": role.name})
                        await after.remove_roles(role)  # Remove the role if unauthorized
                    else:
                        embed = self.create_log_embed("Роль была выдана", modifier, {"role_name": role.name})
                        await log_channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_guild_join(self, guild):
        log_channel = self.bot.get_channel(LOG_CHANNEL_GUILD)
        logs = await guild.audit_logs(limit=1, action=discord.AuditLogAction.bot_add).flatten()
        if logs:
            log_entry = logs[0]
            adder = log_entry.user

            has_permission, countermeasure = await self.check_permissions(adder, "bot_added")

            if has_permission and countermeasure:
                await self.handle_countermeasure(adder, "bot_added", countermeasure, log_channel, {"bot_name": self.bot.user.name})
            else:
                embed = self.create_log_embed("Бот добавлен на сервер", adder)
                await log_channel.send(embed=embed)

def setup(bot):
    bot.add_cog(LoggerCog2(bot))