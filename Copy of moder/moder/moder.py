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
hash_color = "#2f3136"
line = "\u200B\n" + "\u2500" * 40 + "\n\u200B"


def check(m):
    return m.mentions

class act(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name='clear',description='Очистка чата', guild_ids=[1168316446670069841])
    @proverka_dev()
    async def clear(self, ctx: discord.Message, messages: Option(int, "Выберите количество сообщений для удаления", choices=[10, 30, 50, 100, 1000])):

        await ctx.channel.purge(limit=messages)
        await ctx.respond(f"Удалено {messages} сообщений.", ephemeral=True)


    @commands.Cog.listener()
    async def on_application_command_error(self, ctx: discord.ApplicationContext, error):
        if isinstance(error, commands.errors.CheckFailure):
            await ctx.respond("Данная команда вам не доступна!", ephemeral=True)
        else:
            # Log the error or handle other types of errors here
            print(f"An error occurred: {error}")    


    @commands.slash_command(name='action', description='Выдача наказания', guild_ids=[1168316446670069841])
    @proverka_moderator()
    async def act(self, ctx: discord.ApplicationContext, member: discord.Member):
        if ctx.author.id != 991802250722807912:
            if ctx.author.top_role.position < member.top_role.position:
                await ctx.respond("Вы не можете выдать наказание этому пользователю!", ephemeral = True)
                return
            
        if ctx.author.id == member.id:
            await ctx.respond("Вы не можете выдать наказание самому себе!", ephemeral = True)
            return
        user_in_staff_control = db.control.find_one({"member_id": ctx.author.id})
        user_in_staff_moderator = db.moderator.find_one({"member_id": ctx.author.id})
        try:
            cfg_find = cfg.cfg.find_one({"server.server_id": ctx.guild.id})
            ROLEMODERATOR = cfg_find['roles']['ROLEMODERATOR']
            ROLECONTROL = cfg_find['roles']['ROLECONTROL']
            ROLECURATOR = cfg_find['roles']['ROLECURATOR']
            ROLEMASTER = cfg_find['roles']['ROLEMASTER']
            role_moderator = ctx.guild.get_role(ROLEMODERATOR)
            role_control = ctx.guild.get_role(ROLECONTROL)
            role_curator = ctx.guild.get_role(ROLECURATOR)
            role_master = ctx.guild.get_role(ROLEMASTER)
            role_admin = ctx.guild.get_role(1211017017646125077)
            role_sec = ctx.guild.get_role(1269927221024526408)
            role_staff_adm = ctx.guild.get_role(1254418168844124244)
            role_owner = ctx.guild.get_role(1254417808557871174)
            role_dev = ctx.guild.get_role(1224063944956711114)

            moderembed = discord.Embed(title='Меню выдачи/снятия наказания', color=int(hash_color.strip('#'), 16))
            moderembed.add_field(name="> Участник:", value=f"* {member.mention}\n* **ID:** {member.id}",inline=True)
            moderembed.add_field(name="> Автор:", value=f"* {ctx.author.mention}\n* **ID:** {ctx.author.id}", inline=True)

            try:
                moderembed.set_thumbnail(url=member.avatar.url)
            except:
                moderembed.set_thumbnail(url=ctx.guild.icon.url)

            ROLECHATMUTE = cfg_find['chat_mute_role']
            ROLEMUTE = cfg_find['voice_mute_role']
            ROLEBAN = cfg_find['ban_role']
            ROLEPRED = cfg_find['pred_role']
            ROLEWARN = cfg_find['warn_role']
            ROLENEW = cfg_find['role_new']
            mute_role = discord.utils.get(ctx.guild.roles, id=ROLEMUTE)
            ban_role = discord.utils.get(ctx.guild.roles, id=ROLEBAN)
            pred_role = discord.utils.get(ctx.guild.roles, id=ROLEPRED)
            warn_role = discord.utils.get(ctx.guild.roles, id=ROLEWARN)
            role_cmute = discord.utils.get(ctx.guild.roles, id=ROLECHATMUTE)

            role_new = discord.utils.get(ctx.guild.roles, id=ROLENEW)

            mute = Button(label='Мут', style=discord.ButtonStyle.secondary, custom_id='mute',row=1)
            ban = Button(label='Бан', style=discord.ButtonStyle.secondary, custom_id='ban',row=1)
            pred = Button(label='Предупреждение', style=discord.ButtonStyle.secondary, custom_id='pred',row=1)
            warn = Button(label='Варн', style=discord.ButtonStyle.secondary, custom_id='warn',row=1)



            unmute = Button(label='Снять мут', style=discord.ButtonStyle.secondary, custom_id='unmute',row=2)
            unban = Button(label='Снять бан', style=discord.ButtonStyle.secondary, custom_id='unban',row=2)
            unpred = Button(label='Снять предупреждение', style=discord.ButtonStyle.secondary, custom_id='unpred',row=2)
            unwarn = Button(label='Снять варн', style=discord.ButtonStyle.secondary, custom_id='unwarn',row=2)

            stop = Button(emoji='<a:back:1102260579026096159>',label='Отменить', style=discord.ButtonStyle.secondary, custom_id='stop',row = 3)
            LOGCHANNEL = cfg_find['log_channels']['mod_channel']

            logchannel = await bot.fetch_channel(LOGCHANNEL)     

            async def stop_callback(interaction: discord.Interaction):
                if interaction.user == ctx.author:
                    await interaction.response.send_message("* **Завершение команды...**", ephemeral=True)
                    await ctx.delete(delay=3)

            async def unban_callback(interaction: discord.Interaction):
                if interaction.user == ctx.author:

                    if ban_role not in member.roles:
                        await interaction.response.send_message("**У данного пользователя нету бана**", ephemeral=True)
                        return

                    await member.remove_roles(ban_role)

                    await member.add_roles(role_new)

                    voicem = discord.Embed(title='Снятие: Бан', color=int(hash_color.strip('#'), 16))
                    voicem.add_field(name="> Участник:", value=f"* {member.mention}\n* ID: {member.id}",inline=True)
                    voicem.add_field(name="> Автор:", value=f"* {ctx.author.mention}\n* ID: {ctx.author.id}", inline=True)
                    try:
                        voicem.set_thumbnail(url=member.avatar.url)
                    except:
                        voicem.set_thumbnail(url=ctx.guild.icon.url)
                    await interaction.response.edit_message(embed=voicem, view = None)

                    
                    await logchannel.send(embed=voicem, view = None)



            async def unwarn_callback(interaction: discord.Interaction):
                if interaction.user == ctx.author:

                    await member.remove_roles(warn_role)

                    voicem = discord.Embed(title='Снятие: Варн', color=int(hash_color.strip('#'), 16))
                    voicem.add_field(name="> Участник:", value=f"* {member.mention}\n* ID: {member.id}",inline=True)
                    voicem.add_field(name="> Автор:", value=f"* {ctx.author.mention}\n* ID: {ctx.author.id}", inline=True)
                    try:
                        voicem.set_thumbnail(url=member.avatar.url)
                    except:
                        voicem.set_thumbnail(url=ctx.guild.icon.url)

                    await interaction.response.edit_message(embed=voicem, view = None)

                    await logchannel.send(embed=voicem, view = None)

            async def unpred_callback(interaction: discord.Interaction):
                if interaction.user == ctx.author:

                    if pred_role not in member.roles:
                        await interaction.response.send_message("**У данного пользователя нету предупреждения**", ephemeral=True)
                        return

                    await member.remove_roles(pred_role)
                    
                    voicem = discord.Embed(title='Снятие: Предупреждение', color=int(hash_color.strip('#'), 16))
                    voicem.add_field(name="> Участник:", value=f"* {member.mention}\n* ID: {member.id}",inline=True)
                    voicem.add_field(name="> Автор:", value=f"* {ctx.author.mention}\n* ID: {ctx.author.id}", inline=True)
                    try:
                        voicem.set_thumbnail(url=member.avatar.url)
                    except:
                        voicem.set_thumbnail(url=ctx.guild.icon.url)

                    await interaction.response.edit_message(embed=voicem, view = None)

                    await logchannel.send(embed=voicem, view = None)



            async def unmute_callback(interaction: discord.Interaction):
                if interaction.user == ctx.author:

                    voicemute = Button(emoji='<a:voicemute:1102253428236894279>',label='Мут войса', style=discord.ButtonStyle.secondary, custom_id='voicemute')
                    chatmute = Button(emoji='<a:chatmute:1102253416027271229>',label='Мут чата', style=discord.ButtonStyle.secondary, custom_id='chatmute')
                    back = Button(emoji='<a:back:1102260579026096159>',label='Назад', style=discord.ButtonStyle.secondary, custom_id='back')

                    async def back_callback(interaction: discord.Interaction):
                        if interaction.user == ctx.author:

                            await interaction.response.edit_message(embed=moderembed, view=view)

                    async def voicemute_callback(interaction: discord.Interaction):
                        if interaction.user == ctx.author:

                            if mute_role not in member.roles:
                                await interaction.response.send_message("**У данного пользователя нету мута войса**", ephemeral=True)
                                return

                            await member.remove_roles(mute_role)

                            voicem = discord.Embed(title='Снятие: Мут войса', color=int(hash_color.strip('#'), 16))
                            voicem.add_field(name="> Участник:", value=f"* {member.mention}\n* ID: {member.id}",inline=True)
                            voicem.add_field(name="> Автор:", value=f"* {ctx.author.mention}\n* ID: {ctx.author.id}", inline=True)
                            try:
                                voicem.set_thumbnail(url=member.avatar.url)
                            except:
                                voicem.set_thumbnail(url=ctx.guild.icon.url)
                            await interaction.response.edit_message(embed=voicem, view = None)
                            await logchannel.send(embed=voicem, view = None)

                    async def chatmute_callback(interaction: discord.Interaction):
                        if interaction.user == ctx.author:

                            if role_cmute not in member.roles:
                                await interaction.response.send_message("**У данного пользователя нету мута чата**", ephemeral=True)
                                return
                            
                            await member.remove_roles(role_cmute)

                            voicem = discord.Embed(title='Снятие: Мут чата',  color=int(hash_color.strip('#'), 16))
                            voicem.add_field(name="> Участник:", value=f"* {member.mention}\n* ID: {member.id}",inline=True)
                            voicem.add_field(name="> Автор:", value=f"* {ctx.author.mention}\n* ID: {ctx.author.id}", inline=True)
                            try:
                                voicem.set_thumbnail(url=member.avatar.url)
                            except:
                                voicem.set_thumbnail(url=ctx.guild.icon.url)
                            await interaction.response.edit_message(embed=voicem, view = None)
                            await logchannel.send(embed=voicem, view = None)

                    voicemute.callback = voicemute_callback
                    chatmute.callback=chatmute_callback
                    back.callback=back_callback

                    view2 = View()
                    view2.add_item(voicemute)
                    view2.add_item(chatmute)
                    view2.add_item(back)

                    await interaction.response.edit_message(embed=moderembed, view=view2) 

            async def mute_callback(interaction: discord.Interaction):
                if interaction.user == ctx.author:

                    voicemute = Button(emoji='<a:voicemute:1102253428236894279>',label='Мут войса', style=discord.ButtonStyle.secondary, custom_id='voicemute')
                    chatmute = Button(emoji='<a:chatmute:1102253416027271229>',label='Мут чата', style=discord.ButtonStyle.secondary, custom_id='chatmute')
                    back = Button(emoji='<a:back:1102260579026096159>',label='Назад', style=discord.ButtonStyle.secondary, custom_id='back')

                    async def back_callback(interaction: discord.Interaction):
                        if interaction.user == ctx.author:

                            await interaction.response.edit_message(embed=moderembed, view=view)

                    async def voicemute_callback(interaction: discord.Interaction):
                        if interaction.user == ctx.author:

                            class voicemutecount(discord.ui.Modal): 
                                def __init__(self, *args, **kwargs):
                                    super().__init__(*args, **kwargs)
                                    self.add_item(discord.ui.InputText(label='Введите время в минутах', placeholder='Время', min_length=1, max_length=10))
                                    self.add_item(discord.ui.InputText(label='Причина', placeholder='4.2', min_length=1, max_length=10))
                                async def callback(self, interaction: Interaction):
                                    time = None
                                    if int(self.children[0].value) >= 60:
                                        time = f"{round(int(self.children[0].value) / 60, 0)}"
                                        if time == 1:
                                            time += "час"
                                        elif time == 2:
                                            time += "часов"
                                        else:
                                            time += "часа"
                                    else:
                                        time = f"{int(self.children[0].value)} минут"
                                    reason: str = self.children[1].value
                                    voicem = discord.Embed(title='Выдан: Мут войса', color=int(hash_color.strip('#'), 16))
                                    voicem.add_field(name="> Участник:", value=f"* {member.mention}\n* ID: {member.id}",inline=True)
                                    voicem.add_field(name="> Автор:", value=f"* {ctx.author.mention}\n* ID: {ctx.author.id}", inline=True)
                                    voicem.add_field(name='', value=f'Выдан **голосовой мут** пользователю {member.mention} на **{time}** по причине:\n```{reason}```', inline=False)

                                    try:
                                        voicem.set_thumbnail(url=member.avatar.url)
                                    except:
                                        voicem.set_thumbnail(url=ctx.guild.icon.url)
                                    await interaction.response.edit_message(embed=voicem, view = None)
                                    await logchannel.send(embed=voicem, view = None)
                                    await member.add_roles(mute_role)

                                    time = self.children[0].value
                                    moder.history.insert_one(
                                        {
                                            "moderator": ctx.author.id,
                                            "member": member.id,
                                            "member_name": member.name,
                                            "reason": reason,
                                            "type": "mute",
                                            "time": time,
                                            "lastdate": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                            "minutes": 0,
                                        }
                                    )    

                                    history = {
                                        "moderator": ctx.author.id,
                                        "member": member.id,
                                        "member_name": member.name,
                                        "reason": reason,
                                        "type": "mute",
                                        "time": time,
                                        "lastdate": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                        "minutes": 0, 
                                    }

                               

                                    # #обновление истории в объекте history объекта economy в базе данных
                                    db.profile.update_one({"member.member_id": member.id}, {"$push": {"economy.history": history}})

                                    #   
                                    # await logchannel.send(embed=voicem, view = None)     

                                    # last_warn = db.history.find_one({"member.member_id": member.id, "economy.history.type": "mute"}, sort=[("economy.history.lastdate", pymongo.DESCENDING)])
                                    # if last_warn and (datetime.now() - datetime.datetime.strptime(last_warn["economy"]["history"]["lastdate"], "%Y-%m-%d %H:%M:%S")).days < 7:
                                    #     await member.add_roles(warn_role)
                                    #     await ctx.send(f"Пользователь {member.mention} получил варн за 3 последних мута", delete_after=5)
                                    # else:
                                    #     await member.add_roles(mute_role)

                                    if user_in_staff_control:
                                        db.control.update_one({"member_id": ctx.author.id}, {"$inc": {"stats.mutes": 1}})
                                    if user_in_staff_moderator:
                                        db.moderator.update_one({"member_id": ctx.author.id}, {"$inc": {"stats.mutes": 1}})
                                    

                                    

                            await interaction.response.send_modal(voicemutecount(title="Мут войса"))

                    async def chatmute_callback(interaction: discord.Interaction):
                        if interaction.user == ctx.author:
                            class voicemutecount(discord.ui.Modal): 
                                def __init__(self, *args, **kwargs):
                                    super().__init__(*args, **kwargs)
                                    self.add_item(discord.ui.InputText(label='Введите время в минутах', placeholder='Время', min_length=1, max_length=10))
                                    self.add_item(discord.ui.InputText(label='Причина', placeholder='4.2', min_length=1, max_length=10))
                                async def callback(self, interaction: Interaction):
                                    time = None
                                    if int(self.children[0].value) >= 60:
                                        time = f"{round(int(self.children[0].value) / 60, 1)}"
                                        if time == 1:
                                            time += " час"
                                        else:
                                            time += " часа"
                                    else:
                                        time = f"{int(self.children[0].value)} минут"
                                    reason: str = self.children[1].value
                                    voicem = discord.Embed(title='Выдан: Мут чата', color=int(hash_color.strip('#'), 16))
                                    voicem.add_field(name="> Участник:", value=f"* {member.mention}\n* ID: {member.id}",inline=True)
                                    voicem.add_field(name="> Автор:", value=f"* {ctx.author.mention}\n* ID: {ctx.author.id}", inline=True)
                                    voicem.add_field(name='', value=f'Выдан **чат мут** пользователю {member.mention} на **{time}** по причине:\n```{reason}```', inline=False)
                                    try:
                                        voicem.set_thumbnail(url=member.avatar.url)
                                    except:
                                        voicem.set_thumbnail(url=ctx.guild.icon.url)
                                    await interaction.response.edit_message(embed=voicem, view = None)
                                    await logchannel.send(embed=voicem, view = None)
                                    await member.add_roles(role_cmute)

                                    time = self.children[0].value

                                    moder.history.insert_one(
                                        {
                                            "moderator": ctx.author.id,
                                            "member": member.id,
                                            "member_name": member.name,
                                            "reason": reason,
                                            "type": "cmute",
                                            "time": time,
                                            "lastdate": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                            "minutes": 0,
                                        }
                                    )    

                                    history = {
                                        "moderator": ctx.author.id,
                                        "member": member.id,
                                        "member_name": member.name,
                                        "reason": reason,
                                        "type": "cmute",
                                        "time": time,
                                        "lastdate": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                        "minutes": 0, 
                                    }

                               

                                    db.profile.update_one({"member.member_id": member.id}, {"$push": {"economy.history": history}})

                                    if user_in_staff_control:
                                        db.control.update_one({"member_id": ctx.author.id}, {"$inc": {"stats.mutes": 1}})
                                    if user_in_staff_moderator:
                                        db.moderator.update_one({"member_id": ctx.author.id}, {"$inc": {"stats.mutes": 1}})

                                    #   
                                    # await logchannel.send(embed=voicem, view = None)          

                                    # #получаем 3 последних варна
                                    # warns = db.history.find({"member.member_id": member.id, "economy.history.type": "mute"}).sort("lastdate", -1).limit(3)
                                    
                                    # #проверяем на то что последний варн был выдан меньше 7 дней назад, если меньше то баним, если нет то добавляем варн
                                    # for warn in warns:
                                    #     if (datetime.now() - datetime.datetime.strptime(warn["lastdate"], "%Y-%m-%d %H:%M:%S")).days < 7:
                                    #         await member.add_roles(warn_role)
                                    #         await member.add_roles(role_cmute)
                                    #         await ctx.send(f"Пользователь {member.mention} получил варн за 3 мута", delete_after=5)
                                    #         break
                                    #     else:
                                    #         await member.add_roles(role_cmute)
                                    #         break
                                    

                                    

                            await interaction.response.send_modal(voicemutecount(title="Мут чата"))


                    voicemute.callback=voicemute_callback
                    back.callback=back_callback
                    chatmute.callback=chatmute_callback
                    view2 = View()

                    if role_moderator in interaction.user.roles and role_control in interaction.user.roles or role_curator in ctx.author.roles or role_master in ctx.author.roles:
                        view2.add_item(voicemute)
                        view2.add_item(chatmute)

                    elif role_moderator in interaction.user.roles:
                        view2.add_item(voicemute)
                    elif role_control in interaction.user.roles:
                        view2.add_item(chatmute)
                    

                    view2.add_item(back)
                    
                    
                        

                    await interaction.response.edit_message(embed=moderembed, view=view2)

            async def ban_callback(interaction: discord.Interaction):
                if interaction.user == ctx.author:
                    class ban_reason(discord.ui.Modal): 
                                def __init__(self, *args, **kwargs):
                                    super().__init__(*args, **kwargs)
                                    self.add_item(discord.ui.InputText(label='Причина', placeholder='4.2', min_length=1, max_length=100))
                                async def callback(self, interaction: Interaction):
                                    reason: str = self.children[0].value
                                    moderembed = discord.Embed(title='Выдан: Бан', color=int(hash_color.strip('#'), 16))
                                    moderembed.add_field(name="> Участник:", value=f"* {member.mention}\n* ID: {member.id}",inline=True)
                                    moderembed.add_field(name="> Автор:", value=f"* {ctx.author.mention}\n* ID: {ctx.author.id}", inline=True)
                                    moderembed.add_field(name='', value=f'Выдан **бан** пользователю {member.mention} на **30 дней** по причине:\n```{reason}```', inline=False)
                                    try:
                                        moderembed.set_thumbnail(url=member.avatar.url)
                                    except:
                                        moderembed.set_thumbnail(url=ctx.guild.icon.url)
                                    await interaction.response.edit_message(embed=moderembed, view = None)

                                    moder.history.insert_one(
                                        {
                                            "moderator": ctx.author.id,
                                            "member": member.id,
                                            "member_name": member.name,
                                            "reason": reason,
                                            "type": "ban",
                                            "time": "30d",
                                            "lastdate": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                            "days": 0,
                                        }
                                    )    

                                    history = {
                                        "moderator": ctx.author.id,
                                        "member": member.id,
                                        "member_name": member.name,
                                        "reason": reason,
                                        "type": "ban",
                                        "time": "30d",
                                        "lastdate": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                        "days": 0, 
                                    }

                                    db.profile.update_one({"member.member_id": member.id}, {"$push": {"economy.history": history}})

                                      
                                    await logchannel.send(embed=moderembed, view = None)

                                    for role in member.roles:
                                        if role.name != "@everyone":
                                            await member.remove_roles(role)

                                    await member.add_roles(ban_role)

                                    if user_in_staff_control:
                                        db.control.update_one({"member_id": ctx.author.id}, {"$inc": {"stats.bans": 1}})
                                    if user_in_staff_moderator:
                                        db.moderator.update_one({"member_id": ctx.author.id}, {"$inc": {"stats.bans": 1}})

                    await interaction.response.send_modal(ban_reason(title="Выдача бана"))

            async def pred_callback(interaction: discord.Interaction):
                if interaction.user == ctx.author:
                    class pred_reason(discord.ui.Modal): 
                        def __init__(self, *args, **kwargs):
                            super().__init__(*args, **kwargs)
                            self.add_item(discord.ui.InputText(label='Причина', placeholder='4.2', min_length=1, max_length=100))
                        async def callback(self, interaction: Interaction):
                            reason: str = self.children[0].value
                            moderembed = discord.Embed(title='Выдано: Предупреждение', color=int(hash_color.strip('#'), 16))
                            moderembed.add_field(name="> Участник:", value=f"* {member.mention}\n* ID: {member.id}",inline=True)
                            moderembed.add_field(name="> Автор:", value=f"* {ctx.author.mention}\n* ID: {ctx.author.id}", inline=True)
                            moderembed.add_field(name='', value=f'Выдано **предупреждение** пользователю {member.mention} на **1 день** по причине:\n```{reason}```', inline=False)
                            try:
                                moderembed.set_thumbnail(url=member.avatar.url)
                            except:
                                moderembed.set_thumbnail(url=ctx.guild.icon.url)
                            await interaction.response.edit_message(embed=moderembed, view = None)

                            moder.history.insert_one(
                                {
                                    "moderator": ctx.author.id,
                                    "member": member.id,
                                    "member_name": member.name,
                                    "reason": reason,
                                    "type": "pred",
                                    "time": "1d",
                                    "lastdate": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                    "days": 0,
                                }
                            )    

                            history = {
                                "moderator": ctx.author.id,
                                "member": member.id,
                                "member_name": member.name,
                                "reason": reason,
                                "type": "pred",
                                "time": "1d",
                                "lastdate": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                "days": 0, 
                            }

                            db.profile.update_one({"member.member_id": member.id}, {"$push": {"economy.history": history}})

                              
                            await logchannel.send(embed=moderembed, view = None)

                            if pred_role in member.roles:
                                await member.add_roles(mute_role)
                                await member.remove_roles(pred_role)

                            else:
                                await member.add_roles(pred_role)

                            if user_in_staff_control:
                                db.control.update_one({"member_id": ctx.author.id}, {"$inc": {"stats.preds": 1}})
                            if user_in_staff_moderator:
                                db.moderator.update_one({"member_id": ctx.author.id}, {"$inc": {"stats.preds": 1}})

                    await interaction.response.send_modal(pred_reason(title="Выдача предупреждения"))
                    

            async def warn_callback(interaction: discord.Interaction):
                if interaction.user == ctx.author:
                    class warn_reason(discord.ui.Modal): 
                        def __init__(self, *args, **kwargs):
                            super().__init__(*args, **kwargs)
                            self.add_item(discord.ui.InputText(label='Причина', placeholder='4.2', min_length=1, max_length=100))
                        async def callback(self, interaction: Interaction):
                            reason: str = self.children[0].value
                            moderembed = discord.Embed(title='Выдан: Варн', color=int(hash_color.strip('#'), 16))
                            moderembed.add_field(name="> Участник:", value=f"* {member.mention}\n* ID: {member.id}",inline=True)
                            moderembed.add_field(name="> Автор:", value=f"* {ctx.author.mention}\n* ID: {ctx.author.id}", inline=True)
                            moderembed.add_field(name='', value=f'Выдан **варн** пользователю {member.mention} на **7 дней** по причине:\n```{reason}```', inline=False)
                            try:
                                moderembed.set_thumbnail(url=member.avatar.url)
                            except:
                                moderembed.set_thumbnail(url=ctx.guild.icon.url)
                            await interaction.response.edit_message(embed=moderembed, view = None)

                            moder.history.insert_one(
                                {
                                    "moderator": ctx.author.id,
                                    "member": member.id,
                                    "member_name": member.name,
                                    "reason": reason,
                                    "type": "warn",
                                    "time": "7d",
                                    "lastdate": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                    "days": 0,
                                }
                            )    

                            history = {
                                "moderator": ctx.author.id,
                                "member": member.id,
                                "member_name": member.name,
                                "reason": reason,
                                "type": "warn",
                                "time": "7d",
                                "lastdate": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                "days": 0, 
                            }

                            db.profile.update_one({"member.member_id": member.id}, {"$push": {"economy.history": history}})

                                
                            await logchannel.send(embed=moderembed, view = None)

                            await member.add_roles(warn_role)

                            if user_in_staff_control:
                                db.control.update_one({"member_id": ctx.author.id}, {"$inc": {"stats.warns": 1}})
                            if user_in_staff_moderator:
                                db.moderator.update_one({"member_id": ctx.author.id}, {"$inc": {"stats.warns": 1}})

                            # #получаем 3 последних варна
                            # warns = db.history.find({"member.member_id": member.id, "economy.history.type": "warn"}).sort("lastdate", -1).limit(3)
                            
                            # #проверяем на то что последний варн был выдан меньше 7 дней назад, если меньше то баним, если нет то добавляем варн
                            # for warn in warns:
                            #     if (datetime.now() - datetime.datetime.strptime(warn["lastdate"], "%Y-%m-%d %H:%M:%S")).days < 7:
                            #         await member.add_roles(ban_role)
                            #         await ctx.send(f"Пользователь {member.mention} был забанен за 3 варна", delete_after=5)
                            #         break
                            #     else:
                            #         await member.add_roles(warn_role)
                            #         break

                    await interaction.response.send_modal(warn_reason(title="Выдача варна"))


                            




            mute.callback=mute_callback
            ban.callback=ban_callback
            pred.callback=pred_callback
            warn.callback=warn_callback
            unmute.callback=unmute_callback
            unban.callback=unban_callback
            unwarn.callback=unwarn_callback
            unpred.callback=unpred_callback
            stop.callback=stop_callback
            view = View()
            view.add_item(pred)
            view.add_item(mute)
            view.add_item(warn)
            view.add_item(ban)
            
            view.add_item(stop)


            if role_curator in ctx.author.roles or role_master in ctx.author.roles or role_admin in ctx.author.roles or role_sec in ctx.author.roles or role_staff_adm in ctx.author.roles or role_owner in ctx.author.roles or role_dev in ctx.author.roles:
                view.add_item(unpred)
                view.add_item(unmute)
                view.add_item(unban)
                
                view.add_item(unwarn)
                

            await ctx.respond(embed=moderembed, view=view)

        except Exception as e:
            await ctx.respond(f"* **Ошибка. Проверьте, настроили ли вы кфг файлы ролей и каналов!**\n\n{e}\n\n" + ctx.author.name, ephemeral=True)













def setup(bot):
  bot.add_cog(act(bot))  