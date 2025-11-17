# moderation.py
import discord
from discord.ext import commands

MUTE_ROLE_NAME = "Muted"

warnings = {}  # user_id: количество варнов


class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # ---------- CLEAR (1–200) ----------

    @commands.command()
    @commands.has_permissions(manage_messages=True)
    async def clear(self, ctx, amount: int = 5):
        """Удалить сообщения (от 1 до 200)."""
        if amount < 1 or amount > 200:
            return await ctx.send("❌ Укажи число от **1 до 200**. Пример: `!clear 50`")

        deleted = await ctx.channel.purge(limit=amount + 1)
        msg = await ctx.send(f"🧹 Удалено сообщений: **{len(deleted) - 1}**")
        await msg.delete(delay=3)

    # ---------- WARN / WARNS ----------

    @commands.command()
    @commands.has_permissions(manage_messages=True)
    async def warn(self, ctx, member: discord.Member, *, reason="Причина не указана"):
        """Выдать предупреждение."""
        if member.bot:
            return await ctx.send("❌ Нельзя выдать варн боту.")

        warnings[member.id] = warnings.get(member.id, 0) + 1

        await ctx.send(
            f"⚠️ {member.mention} получил предупреждение. Всего: **{warnings[member.id]}**. Причина: {reason}"
        )

    @commands.command()
    async def warns(self, ctx, member: discord.Member = None):
        """Показать количество варнов."""
        member = member or ctx.author
        count = warnings.get(member.id, 0)
        await ctx.send(f"⚠️ У {member.mention} **{count}** предупреждений.")

    # ---------- MUTE / UNMUTE (текст) ----------

    @commands.command()
    @commands.has_permissions(manage_roles=True)
    async def mute(self, ctx, member: discord.Member, *, reason="Не указано"):
        """Выдать мут (текст)."""
        guild = ctx.guild
        mute_role = discord.utils.get(guild.roles, name=MUTE_ROLE_NAME)

        # если роли Muted нет — создаём и настраиваем
        if not mute_role:
            mute_role = await guild.create_role(name=MUTE_ROLE_NAME)
            for channel in guild.channels:
                await channel.set_permissions(
                    mute_role,
                    send_messages=False,
                    speak=False,
                    add_reactions=False,
                )

        await member.add_roles(mute_role)
        await ctx.send(f"🔇 {member.mention} замьючен. Причина: {reason}")

    @commands.command()
    @commands.has_permissions(manage_roles=True)
    async def unmute(self, ctx, member: discord.Member):
        """Снять мут (текст)."""
        mute_role = discord.utils.get(ctx.guild.roles, name=MUTE_ROLE_NAME)
        if mute_role and mute_role in member.roles:
            await member.remove_roles(mute_role)
            await ctx.send(f"🔊 {member.mention} размьючен.")
        else:
            await ctx.send("❌ У пользователя нет мута.")

    # ---------- BAN / UNBAN ----------

    @commands.command()
    @commands.has_permissions(ban_members=True)
    async def ban(self, ctx, member: discord.Member, *, reason="Не указано"):
        """Бан пользователя."""
        await member.ban(reason=reason)
        await ctx.send(f"🔨 {member.mention} забанен. Причина: {reason}")

    @commands.command()
    @commands.has_permissions(ban_members=True)
    async def unban(self, ctx, *, name: str):
        """Разбан по username#0000."""
        banned = await ctx.guild.bans()
        username, discrim = name.split("#")

        for ban_entry in banned:
            user = ban_entry.user
            if user.name == username and user.discriminator == discrim:
                await ctx.guild.unban(user)
                return await ctx.send(f"♻️ Пользователь {user} разбанен.")

        await ctx.send("❌ Пользователь не найден в банах.")


async def setup(bot):
    await bot.add_cog(Moderation(bot))
