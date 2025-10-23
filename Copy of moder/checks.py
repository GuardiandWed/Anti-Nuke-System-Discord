from discord.ext import commands
from cfg import *
from functools import wraps
from mongodbbase import *
def check_group(ctx, allowed_groups):
    # Получаем данные о правах пользователя
    author_perm = db.admin.find_one({"server.id": ctx.guild.id})
    
    # Проверяем, к какой группе принадлежит автор команды
    if ctx.author.id == 991802250722807912 or ctx.author.id == 1134061268735635539:
        author_group = "owner"
    elif ctx.author.id in [admin["id"] for admin in author_perm["admins"]]:
        author_group = "admins"
    elif ctx.author.id in [curator["id"] for curator in author_perm["curators"]]:
        author_group = "curators"
    elif ctx.author.id in [master["id"] for master in author_perm["masters"]]:
        author_group = "masters"
    elif ctx.author.id in [mod["id"] for mod in author_perm["mod/control"]]:
        author_group = "mod/control"
    elif ctx.author.id in [support["id"] for support in author_perm["supports"]]:
        author_group = "supports"
    elif ctx.author.id in [donator["id"] for donator in author_perm["donator"]]:
        author_group = "donator"

    else:
        return False
    
    return author_group in allowed_groups

def proverka_moderator():
    def predicate(ctx):
        role_moderator = ctx.guild.get_role(1211015652114956421)
        role_control = ctx.guild.get_role(1262404716420136994)
        role_curator = ctx.guild.get_role(1211015659668901949)
        role_dev = ctx.guild.get_role(1224063944956711114)
        role_secutiry = ctx.guild.get_role(1269927221024526408)
        role_adm = ctx.guild.get_role(1211017017646125077)
        role_staff_adm = ctx.guild.get_role(1254418168844124244)
        role_owner = ctx.guild.get_role(1254417808557871174)

        if role_moderator in ctx.author.roles or role_control in ctx.author.roles or role_curator in ctx.author.roles or role_dev in ctx.author.roles or role_secutiry in ctx.author.roles or role_adm in ctx.author.roles or role_staff_adm in ctx.author.roles or role_owner in ctx.author.roles:
            return True

    return commands.check(predicate)


def proverka_god():
    def predicate(ctx):
        if ctx.author.id == 991802250722807912 or ctx.author.id == 1134061268735635539:
            return True

    return commands.check(predicate)

def proverka_support_pro():
    def predicate(ctx):
        role_support_pro = ctx.guild.get_role(1256995691394236516)
        if role_support_pro in ctx.author.roles:
            return True

    return commands.check(predicate)

def proverka_support():
    def predicate(ctx):
        role_support = ctx.guild.get_role(1211024762306957433)
        role_curator = ctx.guild.get_role(1211015659668901949)
        role_dev = ctx.guild.get_role(1224063944956711114)
        role_secutiry = ctx.guild.get_role(1269927221024526408)
        role_adm = ctx.guild.get_role(1211017017646125077)
        role_staff_adm = ctx.guild.get_role(1254418168844124244)
        role_owner = ctx.guild.get_role(1254417808557871174)

        if role_support in ctx.author.roles or role_curator in ctx.author.roles or role_dev in ctx.author.roles or role_secutiry in ctx.author.roles or role_adm in ctx.author.roles or role_staff_adm in ctx.author.roles or role_owner in ctx.author.roles:
            return True

    return commands.check(predicate)

def proverka_staff():
    def predicate(ctx):
        role_staff = ctx.guild.get_role(1211021715958800434)
        if role_staff in ctx.author.roles:
            return True

    return commands.check(predicate)

def proverka_dev():
    def predicate(ctx):
        role_curator = ctx.guild.get_role(1211015659668901949)
        role_dev = ctx.guild.get_role(1224063944956711114)
        role_secutiry = ctx.guild.get_role(1269927221024526408)
        role_adm = ctx.guild.get_role(1211017017646125077)
        role_staff_adm = ctx.guild.get_role(1254418168844124244)
        role_owner = ctx.guild.get_role(1254417808557871174)

        if role_curator in ctx.author.roles or role_dev in ctx.author.roles or role_secutiry in ctx.author.roles or role_adm in ctx.author.roles or role_staff_adm in ctx.author.roles or role_owner in ctx.author.roles:
            return True

    return commands.check(predicate)
