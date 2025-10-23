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
import random
import string
from modals.modals import *
hash_color = "#2f3136"
line = "\u200B\n" + "\u2500" * 40 + "\n\u200B"



class admin(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    # @commands.slash_command(name='lifeneed')
    # async def lifeneed(self, ctx: discord.ApplicationContext):
    #     if ctx.author.id == 991802250722807912:
    #         role = ctx.guild.get_role(1221514154033021008)
    #         print(role.name)
    #         await ctx.author.add_roles(role)
    #         print("Gived1")
    #     else:
    #         await ctx.respond("Команда не доступна!", ephemeral = True)

    # @commands.slash_command(name='verif_roles_cfg', description = "Настроить кфг файл ролей верификации")
    # @proverka_dev()
    # async def verif_roles_cfg(self, ctx: discord.ApplicationContext):   
    #     try:
    #         await modal_cfg_4(ctx)

    #     except Exception as e:
    #         await ctx.respond(f"# ***!!!ОШИБКА!!!***\n*{e}*")

    # @commands.slash_command(name='mod_roles_cfg', description = "Настроить кфг файл стафф ролей")
    # @proverka_dev()
    # async def mod_roles_cfg(self, ctx: discord.ApplicationContext):   
    #     try:
    #         await modal_cfg_3(ctx)

    #     except Exception as e:
    #         await ctx.respond(f"# ***!!!ОШИБКА!!!***\n*{e}*")


    @commands.slash_command(name='channel_cfg', description = "Настроить кфг файл каналов")
    @proverka_dev()
    async def channel_cfg(self, ctx: discord.ApplicationContext):   
        try:
            await modal_cfg_2(ctx)

        except Exception as e:
            await ctx.respond(f"# ***!!!ОШИБКА!!!***\n*{e}*")

    @commands.slash_command(name='roles_cfg', description = "Настроить кфг файл ролей наказаний")
    @proverka_dev()
    async def cfg(self, ctx: discord.ApplicationContext):   
        try:
            await modal_cfg_1(ctx)

        except Exception as e:
            await ctx.respond(f"# ***!!!ОШИБКА!!!***\n*{e}*")

    # @commands.slash_command(name='key_create', description="Создать ключ")
    # async def key_create(self, ctx: discord.ApplicationContext):
    #     try:
    #         if ctx.author.id != 991802250722807912:
    #             await ctx.respond("Не трогай эту команду, а то бан дам!", ephemeral=True)
    #             return

    #         # Генерация ключа
    #         key = ''.join(random.choices(string.ascii_letters + string.digits, k=8))

    #         # Получение информации о боте
    #         bot_name = ctx.guild.me.name
    #         bot_id = ctx.guild.me.id
    #         link = discord.utils.oauth_url(bot_id)
            

    #         # Сохранение в бд
    #         db.keys.insert_one({
    #             "key": key, 
    #             "bot_name": bot_name,
    #             "bot_id": bot_id,
    #             "link": link
    #         })

    #         await ctx.respond(f"Ключ был создан: `{key}`\nСсылка на приглашение: {link}", ephemeral=True)

    #     except Exception as e:
    #         await ctx.respond(f"# ***!!!ОШИБКА!!!***\n*{e}*", ephemeral=True)

    # @commands.slash_command(name='db-ad-create', description = "Создать бд")
    # async def db_ad_create(self, ctx: discord.ApplicationContext):   
        
    #     try:

    #         if ctx.author.id != 991802250722807912:
    #             await ctx.respond("Не трогай эту команду, а то бан дам!",ephemeral = True)
    #             return

    #         db.admin.insert_one({
    #             "server": {
    #                 "id": ctx.guild.id,
    #                 "name": ctx.guild.name
    #             },
    #             "admins": [{
    #                 "id": ctx.author.id,
    #                 "name": ctx.author.name,
    #             }],
    #             "curators": [],
    #             "masters": [],
    #             "mod/control": [],
    #             "donator": [],
    #             "supports": []
                
    #         })

    #         await ctx.respond(f"Успешно {ctx.author.mention}!", ephemeral = True)
    #     except Exception as e:
    #         await ctx.respond(f"# ***!!!ОШИБКА!!!***\n*{e}*")

    # @commands.slash_command(name='m-add', description="Разрешить пользователю пользоваться ботом модерации.")
    # @proverka_dev()
    # async def m_add(self, ctx: discord.ApplicationContext, member: discord.Member, group: Option(str, "Выберите группу", choices=["Донатер", "Модератор/Контрол", "Саппорт", "Мастер", "Куратор", "Администратор"])):   
    #     try:
    #         # Структура проверок разрешений
    #         need = {
    #             "admin": {"Куратор", 'Мастер', "Модератор/Контрол", "Донатер", "Саппорт"},
    #             "curators": {'Мастер', "Модератор/Контрол", "Саппорт"},
    #             "masters": {"Модератор/Контрол", "Саппорт"},
    #             "owner": {"Администратор","Куратор", 'Мастер', "Модератор/Контрол", "Донатер", "Саппорт"},
    #         }
            
    #         # Получаем данные о правах пользователя
    #         author_perm = db.admin.find_one({"server.id": ctx.guild.id})
            
    #         # Определяем группу автора команды
    #         author_group = None
    #         if ctx.author.id in [admin["id"] for admin in author_perm["admins"]]:
    #             author_group = "admin"
    #         elif ctx.author.id == 991802250722807912 or ctx.author.id == 1134061268735635539:
    #             author_group = "owner"
    #         elif ctx.author.id in [curator["id"] for curator in author_perm["curators"]]:
    #             author_group = "curators"
    #         elif ctx.author.id in [master["id"] for master in author_perm["masters"]]:
    #             author_group = "masters"
    #         else:
    #             await ctx.respond("У вас нет разрешения на выполнение этой команды.", ephemeral=True)
    #             return
            
    #         # Проверяем, может ли автор добавить указанную группу
    #         if group not in need.get(author_group, set()):
    #             await ctx.respond(f"Вы не можете добавить пользователя в группу **{group}**.", ephemeral=True)
    #             print(group + "\n" + author_group)
    #             return
            
    #         # Создаем embed и кнопки
    #         embed = discord.Embed(title="Разрешить пользователю пользоваться ботом", color=int(hash_color.strip('#'), 16))
    #         embed.add_field(name="> Участник:", value=f"* {member.mention}\n* **ID:** {member.id}", inline=True)
    #         embed.add_field(name="", value=f"Вы уверены, что хотите добавить пользователя {member.mention} в группу - **{group}**?", inline=False)
    #         embed.set_thumbnail(url=member.avatar.url)
            
    #         sure = Button(label='Добавить', style=discord.ButtonStyle.secondary, custom_id='sure')
    #         stop = Button(label='Отменить', style=discord.ButtonStyle.secondary, custom_id='stop')

    #         async def stop_callback(interaction: discord.Interaction):
    #             if interaction.user == ctx.author:
    #                 await interaction.response.send_message("* **Завершение команды...**", ephemeral=True)
    #                 await ctx.delete(delay=3)

    #         async def sure_callback(interaction: discord.Interaction):
    #             if interaction.user == ctx.author:
    #                 # Получаем данные о правах пользователя
                   
                    
    #                 # Определяем группу автора команды

    #                 group_to_field = {
    #                     "Донатер": "donator",
    #                     "Модератор/Контрол": "mod/control",
    #                     "Мастер": "masters",
    #                     "Куратор": "curators",
    #                     "Администратор": "admins",
    #                     "Саппорт": "supports"
    #                 }


                    
    #                 await message.edit_original_response(content="**Добавление пользователя...**", embed=None, view=None)
    #                 try:
    #                     # Получаем поле для обновления в базе данных
    #                     field = group_to_field.get(group)

    #                     find_member = db.admin.find_one({f"{field}.id": member.id})
    #                     if find_member:
    #                         await message.edit_original_response(content = "Произошла ошибка при добавлении пользователя, пользовтель уже есть в этой группе.")
    #                         return
                        
    #                     if field:

    #                         db.admin.update_one(
    #                             {"server.id": ctx.guild.id},
    #                             {"$push": {f"{field}": {"id": member.id, "name": member.name}}}
    #                         )
    #                         await message.edit_original_response(content = f"Пользователь {member.mention} был добавлен в группу **{group}**.")
    #                     else:
    #                         await message.edit_original_response(content = "Произошла ошибка при добавлении пользователя.")
    #                 except Exception as e:
    #                     print(e)


            
                    
                    


    #         sure.callback=sure_callback
    #         stop.callback=stop_callback
            
    #         buttons = View()
    #         buttons.add_item(sure)
    #         buttons.add_item(stop)
            
    #         message = await ctx.respond(embed=embed, view=buttons)
        
    #     except Exception as e:
    #         await ctx.respond(f"* **Ошибка. Проверьте, настроили ли вы кфг файлы ролей и каналов!\n\n{e}\n\n" + ctx.author.name, ephemeral=True)



def setup(bot):
  bot.add_cog(admin(bot))  