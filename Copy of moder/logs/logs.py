import discord
from discord.ext import commands
import datetime
from mongodbbase import *
from cfg import *
import asyncio

LOG_CHANNEL_ID = 1249652160682262539
LOG_ROLES_ID = 1270314458962464788
LOG_CHANNELS_ID = 1270306277230252053
LOG_ROLES_ID = 4214

class LoggerCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def create_log_embed(self, action, member, description=None):
        embed = discord.Embed(title="Логи", description=f"### {action}", color=0x2f3136)
        embed.add_field(
            name="> Информация",
            value=f"* {member.mention}\n* ID: {member.id}\n* Время: {datetime.datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC",
            inline=False
        )
        if description:
            embed.add_field(name="Описание", value=description, inline=False)
        return embed

    @commands.Cog.listener()
    async def on_member_join(self, member):
        role = member.guild.get_role(1263526488972726342)
        await member.add_roles(role)

        role1 = member.guild.get_role(1211017736176537720)
        role2 = member.guild.get_role(1211017884499841084)
        role3 = member.guild.get_role(1263526662776033374)

        await asyncio.sleep(2)

        if role1 in member.roles or role2 in member.roles or role3 in member.roles:
            await member.remove_roles(role)
        
        channel = self.bot.get_channel(1270367493013377095)
        embed = self.create_log_embed("Пользователь присоединился", member)
        await channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_member_remove(self, member):
        await asyncio.sleep(2)
        channel = self.bot.get_channel(1270367493013377095)
        embed = self.create_log_embed("Пользователь покинул сервер", member)
        await channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_member_ban(self, guild, member):
        await asyncio.sleep(2)
        channel = self.bot.get_channel(1270367493013377095)
        logs = await guild.audit_logs(limit=1, action=discord.AuditLogAction.ban).flatten()
        if logs:
            log_entry = logs[0]
            embed = self.create_log_embed("Пользователь был забанен", member, description=f"Автор: {log_entry.user.mention}")
            await channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_member_unban(self, guild, member):
        await asyncio.sleep(2)
        channel = self.bot.get_channel(1270367493013377095)
        logs = await guild.audit_logs(limit=1, action=discord.AuditLogAction.unban).flatten()
        if logs:
            log_entry = logs[0]
            embed = self.create_log_embed("Пользователь был разбанен", member, description=f"Автор: {log_entry.user.mention}")
            await channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_message_delete(self, message):
        if message.author.bot:
            return
        await asyncio.sleep(2)
        channel = self.bot.get_channel(1270367246367199282)
        logs = await message.guild.audit_logs(limit=1, action=discord.AuditLogAction.message_delete).flatten()
        if logs:
            log_entry = logs[0]
            embed = self.create_log_embed("Сообщение было удалено", message.author, description=f"Автор: {log_entry.user.mention}")
            embed.add_field(name="Содержание", value=message.content, inline=False)
            await channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_message_edit(self, before, after):
        if before.author.bot:
            return
        await asyncio.sleep(2)
        channel = self.bot.get_channel(1270367246367199282)
        logs = await before.guild.audit_logs(limit=1, action=discord.AuditLogAction.message_edit).flatten()
        if logs:
            log_entry = logs[0]
            embed = self.create_log_embed("Сообщение было отредактировано", before.author, description=f"Автор: {log_entry.user.mention}")
            embed.add_field(name="До", value=before.content, inline=False)
            embed.add_field(name="После", value=after.content, inline=False)
            await channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_guild_role_create(self, role):
        await asyncio.sleep(2)
        channel = await self.bot.fetch_channel(1270314458962464788)
        logs = await role.guild.audit_logs(limit=1, action=discord.AuditLogAction.role_create).flatten()
        if logs:
            log_entry = logs[0]
            embed = self.create_log_embed("Роль была создана", log_entry.user, description=f"Роль: {role.name}")
            await channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_guild_role_delete(self, role):
        await asyncio.sleep(2)
        channel = await self.bot.fetch_channel(1270314458962464788)
        logs = await role.guild.audit_logs(limit=1, action=discord.AuditLogAction.role_delete).flatten()
        if logs:
            log_entry = logs[0]
            embed = self.create_log_embed("Роль была удалена", log_entry.user, description=f"Роль: {role.name}")
            await channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_guild_role_update(self, before, after):
        await asyncio.sleep(2)
        channel = await self.bot.fetch_channel(1270314458962464788)
        logs = await after.guild.audit_logs(limit=1, action=discord.AuditLogAction.role_update).flatten()
        if logs:
            log_entry = logs[0]
            embed = self.create_log_embed("Роль была обновлена", log_entry.user)
            if before.name != after.name:
                embed.add_field(name="Название", value=f"{before.name} -> {after.name}", inline=False)
            if before.permissions != after.permissions:
                embed.add_field(name="Права", value=f"{before.permissions} -> {after.permissions}", inline=False)
            await channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_member_update(self, before, after):
        await asyncio.sleep(2)
        channel = await self.bot.fetch_channel(1270314458962464788)
        logs = await after.guild.audit_logs(limit=1, action=discord.AuditLogAction.member_role_update).flatten()
        if logs:
            log_entry = logs[0]
            removed_roles = [role for role in before.roles if role not in after.roles]
            added_roles = [role for role in after.roles if role not in before.roles]
            if added_roles:
                embed = self.create_log_embed("Роль была добавлена пользователю", log_entry.user, description=f"Пользователь: {after.mention}")
                embed.add_field(name="Добавленные роли", value=", ".join(role.name for role in added_roles), inline=False)
                await channel.send(embed=embed)
            if removed_roles:
                embed = self.create_log_embed("Роль была снята с пользователя", log_entry.user, description=f"Пользователь: {after.mention}")
                embed.add_field(name="Удаленные роли", value=", ".join(role.name for role in removed_roles), inline=False)
                await channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_guild_channel_create(self, channel):
        await asyncio.sleep(2)
        log_channel = self.bot.get_channel(LOG_CHANNELS_ID)
        logs = await channel.guild.audit_logs(limit=1, action=discord.AuditLogAction.channel_create).flatten()
        if logs:
            log_entry = logs[0]
            if log_entry.user.bot:
                return
            action = "Категория была создана" if isinstance(channel, discord.CategoryChannel) else "Канал был создан"
            embed = self.create_log_embed(action, log_entry.user, description=f"Канал: {channel.name}")
            await log_channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_guild_channel_delete(self, channel):
        await asyncio.sleep(2)
        log_channel = self.bot.get_channel(LOG_CHANNELS_ID)
        logs = await channel.guild.audit_logs(limit=1, action=discord.AuditLogAction.channel_delete).flatten()
        if logs:
            log_entry = logs[0]
            if log_entry.user.bot:
                return
            action = "Категория была удалена" if isinstance(channel, discord.CategoryChannel) else "Канал был удален"
            embed = self.create_log_embed(action, log_entry.user, description=f"Канал: {channel.name}")
            await log_channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_guild_channel_update(self, before, after):
        await asyncio.sleep(2)
        log_channel = self.bot.get_channel(LOG_CHANNELS_ID)
        logs = await after.guild.audit_logs(limit=1, action=discord.AuditLogAction.channel_update).flatten()
        if logs:
            log_entry = logs[0]
            action = "Категория была обновлена" if isinstance(after, discord.CategoryChannel) else "Канал был обновлен"
            embed = self.create_log_embed(action, log_entry.user)
            if before.name != after.name:
                embed.add_field(name="Название", value=f"{before.name} -> {after.name}", inline=False)
            await log_channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_guild_update(self, before, after):
        await asyncio.sleep(2)
        channel = self.bot.get_channel(LOG_CHANNEL_ID)
        logs = await after.audit_logs(limit=1, action=discord.AuditLogAction.guild_update).flatten()
        if logs:
            log_entry = logs[0]
            embed = self.create_log_embed("Сервер был обновлен", log_entry.user)
            if before.name != after.name:
                embed.add_field(name="Название", value=f"{before.name} -> {after.name}", inline=False)
            await channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        await asyncio.sleep(2)
        channel = self.bot.get_channel(1270731507715145829)
        
        # Проверяем, был ли пользователь перемещён кем-то или сам перешёл
        if before.channel != after.channel:
            if before.channel is None:
                # Пользователь присоединился к голосовому каналу
                action = "Пользователь присоединился к голосовому каналу"
                embed = self.create_log_embed(action, member)
                embed.add_field(name="Канал", value=after.channel.name, inline=False)
                await channel.send(embed=embed)
            elif after.channel is None:
                # Пользователь покинул голосовой канал
                action = "Пользователь покинул голосовой канал"
                embed = self.create_log_embed(action, member)
                embed.add_field(name="Канал", value=before.channel.name, inline=False)
                await channel.send(embed=embed)
            else:
                # Пользователь переместился сам
                logs = await member.guild.audit_logs(limit=1, action=discord.AuditLogAction.member_move).flatten()
                # Проверяем, не переместил ли его кто-то другой
                if logs and logs[0].target == member and (datetime.datetime.utcnow() - logs[0].created_at).total_seconds() < 10:
                    # Если его переместил кто-то другой
                    action = "Пользователь был перемещён"
                    embed = self.create_log_embed(action, member, description=f"Автор перемещения: {logs[0].user.mention}")
                    embed.add_field(name="Из канала", value=before.channel.name, inline=False)
                    embed.add_field(name="В канал", value=after.channel.name, inline=False)
                else:
                    # Если пользователь сам переместился
                    action = "Пользователь перешёл в другой голосовой канал"
                    embed = self.create_log_embed(action, member)
                    embed.add_field(name="Из канала", value=before.channel.name, inline=False)
                    embed.add_field(name="В канал", value=after.channel.name, inline=False)
                await channel.send(embed=embed)

def setup(bot):
    bot.add_cog(LoggerCog(bot))
