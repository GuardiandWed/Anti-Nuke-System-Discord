import discord
from discord.ext import commands
from discord.interactions import Interaction
from discord.ui import Select, View, Button
import datetime
from random import randint
from mongodbbase import *
import asyncio
from checks import *
from cfg import *

def check(m):
    return m.mentions

hash_color = "#2f3136"
line = "\u200B\n" + "\u2500" * 40 + "\n\u200B"

class verify(commands.Cog):

    def __init__(self, bot):
        self.bot = bot  

    @commands.slash_command(name="verify", description="Верификация человека")
    @proverka_support()
    async def uwu(self, ctx: discord.Message, member: discord.Member):
        
        try:
            cfg_find = cfg.cfg.find_one({"server.server_id": ctx.guild.id})
            ROLEBOY = cfg_find['role_man']
            ROLEGIRL= cfg_find['role_girl']
            ROLENONE= cfg_find['role_none']
            ROLENEW= cfg_find['role_new']
            VERIFLOG= cfg_find['log_channels']['verif_channel']
            verifed = db.profile.find_one({"member.member_id": member.id})
            logchannel = ctx.guild.get_channel(VERIFLOG)
            if verifed['verifed']['verifed'] == False:
                ifverifed = ''
                if verifed['verifed']['verifed'] == True:
                    ifverifed = 'Да'
                else:
                    ifverifed = 'Нет'

                ifhistory = ''
                history_count = len(verifed['economy']['history'])
                if history_count == 0:
                    ifhistory = 'Пользователь не имеет истории нарушений'
                else:
                    ifhistory = f'Пользователь имеет {history_count} нарушений'


                membermobile = ""
                if member.is_on_mobile():
                    membermobile = "Телефон"
                else:
                    membermobile = "Компьютер"


                role_man = discord.utils.get(ctx.guild.roles, id=ROLEBOY)
                role_girl =  discord.utils.get(ctx.guild.roles, id=ROLEGIRL)
                role_none = discord.utils.get(ctx.guild.roles, id=ROLENONE)
                role_new = discord.utils.get(ctx.guild.roles, id=ROLENEW)

               
            

                verifembed = discord.Embed(title=f"Верификация пользователя {member.name}", color=int(hash_color.strip('#'), 16))
                verifembed.add_field(name='', value=f"> **Участник**:\n* {member.mention}\n* **ID**: {member.id}\n* **Саппорт:** {ctx.author.mention}", inline=True)
                verifembed.add_field(name='', value=f"> **Информация**:\n* **Устройство:** {membermobile}\n* **Регистрация:** {member.created_at.strftime('%d.%m.%Y')}\n* **Зашёл**: {member.joined_at.strftime('%d.%m.%Y')}", inline=True)

                verifembed.set_thumbnail(url="https://cdn.discordapp.com/attachments/1101199134062563398/1102217100292001802/check-mark-computer-icons-clip-art-white-checkmark-94645f383f39cbd0cae877fd0050c531.png")

                history = Button(label="История нарушений", style=discord.ButtonStyle.secondary,row=2, custom_id="history")
                verif = Button(label="История верификаций", style=discord.ButtonStyle.secondary,row=2, custom_id="verif")
                man = Button(emoji="<a:avatarman:1102225914726727784>", style=discord.ButtonStyle.secondary, custom_id="man")
                girl = Button(emoji="<a:avatarfemale:1102225965708476497>", style=discord.ButtonStyle.secondary, custom_id="girl")
                none = Button(emoji='<a:trashbin:1102223129335562321>', style=discord.ButtonStyle.secondary, custom_id="none")

                async def history_callback(interaction: discord.Interaction):
                    if interaction.user == ctx.author:
                        historyembed = discord.Embed(title=f"История нарушений пользователя {member.name}", color=int(hash_color.strip('#'), 16))
                        historyembed.add_field(name='', value=f"> **Участник**:\n* {member.mention}\n* **ID**: {member.id}\n* **История нарушений**: {ifhistory}", inline=True)

                        await interaction.response.send_message(embed=historyembed, ephemeral=True, view = None)


                async def verif_callback(interaction: discord.Interaction):
                    if interaction.user == ctx.author:
                        verifyembed = discord.Embed(title=f"История верификаций пользователя {member.name}", color=int(hash_color.strip('#'), 16))
                        verifyembed.add_field(name='', value=f"> **Участник**:\n* {member.mention}\n* **ID**: {member.id}\n* **Верифицирован**: {ifverifed}", inline=True)
                        if verifed:
                            author_id = verifed['verifed']['author_id']
                            verif_date = verifed['verifed']['date']

                            if verif_date == None:
                                verif_date = "Нету"


                            if author_id is not None:
                                
                                verify_autor = await ctx.guild.fetch_member(author_id)
                                verifyembed.add_field(name='', value=f"> **Автор верификации**:\n* {verify_autor.mention}\n* **ID**: {verify_autor.id}\n* **Дата верификации**: {verif_date}", inline=True)
                            else:
                                verifyembed.add_field(name='', value=f"> **Автор верификации**:\n* Нету\n* **ID**: Нету\n* **Дата верификации**: {verif_date}", inline=True)


                                
                            
                           
                            

                            

                            

                        await interaction.response.send_message(embed=verifyembed, ephemeral=True, view = None)

                async def man_callback(interaction: discord.Interaction):
                    if interaction.user == ctx.author:

                        db.profile.update_one({'member.member_id': member.id}, {'$set': {'verifed': {'author_id': ctx.author.id,'verifed': True, 'author_name': ctx.author.name, 'date': datetime.datetime.now().strftime('%d.%m.%Y')}}})

                        verifed = db.profile.find_one({'member.member_id': member.id})

                        

                        ifverifed = ''
                        if verifed['verifed']['verifed'] == True:
                            ifverifed = 'Да'
                        else:
                            ifverifed = 'Нет'

                        manembed = discord.Embed(title=f'Верификация пользователя {member.name}', color=int(hash_color.strip('#'), 16))
                        manembed.add_field(name='', value=f"> **Участник**:\n* {member.mention}\n* **ID**: {member.id}\n* **Саппорт:** {ctx.author.mention}", inline=True)
                        if verifed:
                            manembed.add_field(name='', value=f"> **Информация**:\n* **Верифицирован:** {ifverifed}\n* **Пол:** Мужской\n* **Дата верификации**: {verifed['verifed']['date']}", inline=True)

                        
                        await interaction.response.edit_message(embed=manembed, view = None)

                        await logchannel.send(embed=manembed, view = None)

                        await member.add_roles(role_man)
                        await member.remove_roles(role_new)


                async def girl_callback(interaction: discord.Interaction):
                    if interaction.user == ctx.author:

                        db.profile.update_one({'member.member_id': member.id}, {'$set': {'verifed': {'author_id': ctx.author.id,'verifed': True, 'author_name': ctx.author.name, 'date': datetime.datetime.now().strftime('%d.%m.%Y')}}})

                        verifed = db.profile.find_one({'member.member_id': member.id})

                       

                        ifverifed = ''
                        if verifed['verifed']['verifed'] == True:
                            ifverifed = 'Да'
                        else:
                            ifverifed = 'Нет'

                        girlembed = discord.Embed(title=f'Верификация пользователя {member.name}', color=int(hash_color.strip('#'), 16))
                        girlembed.add_field(name='', value=f"> **Участник**:\n* {member.mention}\n* **ID**: {member.id}\n* **Саппорт:** {ctx.author.mention}", inline=True)
                        if verifed:
                            girlembed.add_field(name='', value=f"> **Информация**:\n* **Верифицирован:** {ifverifed}\n* **Пол:** Женский\n* **Дата верификации**: {verifed['verifed']['date']}", inline=True)

                        await interaction.response.edit_message(embed=girlembed, view = None)

                        
                        await logchannel.send(embed=girlembed, view = None)

                        await member.add_roles(role_girl)
                        await member.remove_roles(role_new)



                async def none_callback(interaction: discord.Interaction):
                    if interaction.user == ctx.author:

                        

                        class Moder_none(discord.ui.Modal):
                            def __init__(self, *args, **kwargs):
                                super().__init__(*args, **kwargs)
                                self.add_item(discord.ui.InputText(label='Причина', placeholder='Введите причину', min_length=3, max_length=100, row=0))
                            async def callback(self, interaction: Interaction):
                                db.profile.update_one({'member.member_id': member.id}, {'$set': {'verifed': {'author_id': ctx.author.id,'verifed': True, 'author_name': ctx.author.name, 'date': datetime.datetime.now().strftime('%d.%m.%Y')}}})

                                verifed = db.profile.find_one({'member.member_id': member.id})
                                NONECHANNEL = cfg_find['log_channels']['non_verif_channel']
                                logchannel = ctx.guild.get_channel(NONECHANNEL)
                                noneembed = discord.Embed(title=f'Выдача недопуска {member.name}', color=int(hash_color.strip('#'), 16))
                                noneembed.add_field(name='', value=f"> **Участник**:\n* {member.mention}\n* **ID**: {member.id}\n* **Саппорт:** {ctx.author.mention}", inline=True)
                                if verifed:
                                    noneembed.add_field(name='', value=f"> **Информация**:\n* **Верифицирован:** {ifverifed}\n* **Вид:** Недопуск\n* **Дата верификации**: {verifed['verifed']['date']}", inline=True)
                                noneembed.add_field(name='', value=f'Выдан **Недопуск** пользователю {member.mention} по причине:\n```{self.children[0].value}```', inline=False)
                                await interaction.response.edit_message(embed=noneembed, view = None)
                                await logchannel.send(embed=noneembed, view = None)

                                await member.add_roles(role_none)
                                await member.remove_roles(role_new)

                        await interaction.response.send_modal(Moder_none(title="Выдача недопуска"))

                        

                        

                                

                
                none.callback=none_callback
                girl.callback=girl_callback
                man.callback=man_callback
                history.callback=history_callback
                verif.callback=verif_callback
                view = View()
                view.add_item(man)
                view.add_item(girl)
                view.add_item(none)
                view.add_item(history)
                view.add_item(verif)
                
        
                await ctx.respond(embed=verifembed, view=view)
            else:
                ifverifed = ''
                if verifed['verifed']['verifed'] == True:
                    ifverifed = 'Да'
                else:
                    ifverifed = 'Нет'

                ifhistory = ''
                history_count = len(verifed['economy']['history'])
                if history_count == 0:
                    ifhistory = 'Пользователь не имеет истории нарушений'
                else:
                    ifhistory = f'Пользователь имеет {history_count} нарушений'


                membermobile = ""
                if member.is_on_mobile():
                    membermobile = "Телефон"
                else:
                    membermobile = "Компьютер"


                role_man = discord.utils.get(ctx.guild.roles, id=ROLEBOY)
                role_girl =  discord.utils.get(ctx.guild.roles, id=ROLEGIRL)
                role_none = discord.utils.get(ctx.guild.roles, id=ROLENONE)
                role_new = discord.utils.get(ctx.guild.roles, id=ROLENEW)
                
                verifembed = discord.Embed(title=f'Пользователь {member.name} уже верифицирован', color=int(hash_color.strip('#'), 16))
                verifembed.add_field(name='', value=f"> **Участник**:\n* {member.mention}\n* **ID**: {member.id}\n* **Саппорт:** {ctx.author.mention}", inline=True)
                verifembed.add_field(name='', value=f"> **Информация**:\n* **Устройство:** {membermobile}\n* **Регистрация:** {member.created_at.strftime('%d.%m.%Y')}\n* **Зашёл**: {member.joined_at.strftime('%d.%m.%Y')}", inline=True)
 

                again = discord.ui.Button(emoji="<a:rounded:1102271282936041515>",label='Верифицировать снова', style=discord.ButtonStyle.secondary, custom_id='again')
                history = Button(label="История нарушений", style=discord.ButtonStyle.secondary,row=2, custom_id="history")
                verif = Button(label="История верификаций", style=discord.ButtonStyle.secondary,row=2, custom_id="verif")

                async def again_callback(interaction: discord.Interaction):
                    if interaction.user == ctx.author:
                        history = Button(label="История нарушений", style=discord.ButtonStyle.secondary,row=2, custom_id="history")
                        verif = Button(label="История верификаций", style=discord.ButtonStyle.secondary,row=2, custom_id="verif")
                        man = Button(emoji="<a:avatarman:1102225914726727784>", style=discord.ButtonStyle.secondary, custom_id="man")
                        girl = Button(emoji="<a:avatarfemale:1102225965708476497>", style=discord.ButtonStyle.secondary, custom_id="girl")
                        none = Button(emoji='<a:trashbin:1102223129335562321>', style=discord.ButtonStyle.secondary, custom_id="none")

                        async def history_callback(interaction: discord.Interaction):
                            if interaction.user == ctx.author:
                                historyembed = discord.Embed(title=f"История нарушений пользователя {member.name}", color=int(hash_color.strip('#'), 16))
                                historyembed.add_field(name='', value=f"> **Участник**:\n* {member.mention}\n* **ID**: {member.id}\n* **История нарушений**: {ifhistory}", inline=True)

                                await interaction.response.send_message(embed=historyembed, ephemeral=True, view = None)


                        async def verif_callback(interaction: discord.Interaction):
                            if interaction.user == ctx.author:
                                verifyembed = discord.Embed(title=f"История верификаций пользователя {member.name}", color=int(hash_color.strip('#'), 16))
                                verifyembed.add_field(name='', value=f"> **Участник**:\n* {member.mention}\n* **ID**: {member.id}\n* **Верифицирован**: {ifverifed}", inline=True)
                                if verifed:
                                    author_id = verifed['verifed']['author_id']
                                    verify_autor = await ctx.guild.fetch_member(author_id)

                                    verifyembed.add_field(name='', value=f"> **Автор верификации**:\n* {verify_autor.mention}\n* **ID**: {verify_autor.id}\n* **Дата верификации**: {verifed['verifed']['date']}", inline=True)

                                await interaction.response.send_message(embed=verifyembed, ephemeral=True, view = None)

                        async def man_callback(interaction: discord.Interaction):
                            if interaction.user == ctx.author:

                                db.profile.update_one({'member.member_id': member.id}, {'$set': {'verifed': {'author_id': ctx.author.id,'verifed': True, 'author_name': ctx.author.name, 'date': datetime.datetime.now().strftime('%d.%m.%Y')}}})

                                verifed = db.profile.find_one({'member.member_id': member.id})

                                

                                manembed = discord.Embed(title=f'Верификация пользователя {member.name}', color=int(hash_color.strip('#'), 16))
                                manembed.add_field(name='', value=f"> **Участник**:\n* {member.mention}\n* **ID**: {member.id}\n* **Саппорт:** {ctx.author.mention}", inline=True)
                                if verifed:
                                    manembed.add_field(name='', value=f"> **Информация**:\n* **Верифицирован:** {ifverifed}\n* **Пол:** Мужской\n* **Дата верификации**: {verifed['verifed']['date']}", inline=True)

                                
                                await interaction.response.edit_message(embed=manembed, view = None)

                                await logchannel.send(embed=manembed, view = None)

                                if role_girl in member.roles:
                                    await member.remove_roles(role_girl)
                                await member.add_roles(role_man)
                                await member.remove_roles(role_new)


                        async def girl_callback(interaction: discord.Interaction):
                            if interaction.user == ctx.author:

                                db.profile.update_one({'member.member_id': member.id}, {'$set': {'verifed': {'author_id': ctx.author.id,'verifed': True, 'author_name': ctx.author.name, 'date': datetime.datetime.now().strftime('%d.%m.%Y')}}})

                                verifed = db.profile.find_one({'member.member_id': member.id})

                                

                                girlembed = discord.Embed(title=f'Верификация пользователя {member.name}', color=int(hash_color.strip('#'), 16))
                                girlembed.add_field(name='', value=f"> **Участник**:\n* {member.mention}\n* **ID**: {member.id}\n* **Саппорт:** {ctx.author.mention}", inline=True)
                                if verifed:
                                    girlembed.add_field(name='', value=f"> **Информация**:\n* **Верифицирован:** {ifverifed}\n* **Пол:** Женский\n* **Дата верификации**: {verifed['verifed']['date']}", inline=True)
                                await interaction.response.edit_message(embed=girlembed, view = None)

                                await logchannel.send(embed=girlembed, view = None)

                                if role_man in member.roles:
                                    await member.remove_roles(role_man)
                                await member.add_roles(role_girl)
                                await member.remove_roles(role_new)



                        async def none_callback(interaction: discord.Interaction):
                            if interaction.user == ctx.author:

                                

                                class Moder_none(discord.ui.Modal):
                                    def __init__(self, *args, **kwargs):
                                        super().__init__(*args, **kwargs)
                                        self.add_item(discord.ui.InputText(label='Причина', placeholder='Введите причину', min_length=3, max_length=100, row=0))
                                    async def callback(self, interaction: Interaction):
                                        db.profile.update_one({'member.member_id': member.id}, {'$set': {'verifed': {'author_id': ctx.author.id,'verifed': True, 'author_name': ctx.author.name, 'date': datetime.datetime.now().strftime('%d.%m.%Y')}}})

                                        verifed = db.profile.find_one({'member.member_id': member.id})

                                        logchannel = ctx.guild.get_channel(NONECHANNEL)
                                        noneembed = discord.Embed(title=f'Выдача недопуска {member.name}', color=int(hash_color.strip('#'), 16))
                                        noneembed.add_field(name='', value=f"> **Участник**:\n* {member.mention}\n* **ID**: {member.id}\n* **Саппорт:** {ctx.author.mention}", inline=True)
                                        if verifed:
                                            noneembed.add_field(name='', value=f"> **Информация**:\n* **Верифицирован:** {ifverifed}\n* **Вид:** Недопуск\n* **Дата верификации**: {verifed['verifed']['date']}", inline=True)
                                        noneembed.add_field(name='', value=f'Выдан **Недопуск** пользователю {member.mention} по причине:\n```{self.children[0].value}```', inline=False)
                                        await interaction.response.edit_message(embed=noneembed, view = None)
                                        await logchannel.send(embed=noneembed, view = None)

                                        if role_man in member.roles:
                                            await member.remove_roles(role_man)
                                        if role_girl in member.roles:
                                            await member.remove_roles(role_girl)
                                        await member.add_roles(role_none)
                                        await member.remove_roles(role_new)

                                await interaction.response.send_modal(Moder_none(title="Выдача недопуска"))

        
                        none.callback=none_callback
                        girl.callback=girl_callback
                        man.callback=man_callback
                        history.callback=history_callback
                        verif.callback=verif_callback
                        view = View()
                        view.add_item(man)
                        view.add_item(girl)
                        view.add_item(none)
                        view.add_item(history)
                        view.add_item(verif)
                        
                
                        await interaction.response.edit_message(embed=verifembed, view=view)

                again.callback=again_callback
                viewmain = View()
                viewmain.add_item(again)

                        
                await ctx.respond(embed=verifembed, view=viewmain)

                    
            

        except Exception as e:
            await ctx.respond(f"* **Ошибка. Проверьте, настроили ли вы кфг файлы ролей и каналов!\n\n{e}\n\n" + ctx.author.name, ephemeral=True)
           
    

def setup(bot):
  bot.add_cog(verify(bot))  