import logging
from discord.ext import commands
import discord
from config import Config

logger = logging.getLogger(__name__)

async def setup(bot):
    @bot.command()
    async def Hola(ctx):
        await ctx.send(f"Hola! Soy Pana, tu asistente personal. ¿En qué puedo ayudarte {ctx.author.mention}?")

    @bot.command()
    async def Say(ctx, *, texto: str):
        try:
            await ctx.message.delete()
            await ctx.send(texto)
        except discord.Forbidden:
            await ctx.send("❌ No tengo permisos para eliminar mensajes.")
        except Exception as e:
            logger.error(f"Error in Say command: {e}", exc_info=True)
            await ctx.send(f"❌ Error: {str(e)}")

    @bot.command()
    async def Ping(ctx, user: discord.Member, cantidadPing: int, *args: str):
        if cantidadPing > Config.MAX_PING_COUNT:
            await ctx.send(f"⚠️ No puedes hacer más de {Config.MAX_PING_COUNT} pings.")
            return
        if cantidadPing < 1:
            await ctx.send("⚠️ Debes especificar al menos 1 ping.")
            return
        mensaje = " ".join(args) if args else ""
        try:
            for _ in range(cantidadPing):
                await ctx.send(f"{user.mention} {mensaje}")
        except Exception as e:
            logger.error(f"Error in Ping command: {e}", exc_info=True)
            await ctx.send(f"❌ Error: {str(e)}")

    @bot.command()
    async def Avatar(ctx, user: discord.Member = None):
        try:
            user = user or ctx.author
            embed = discord.Embed(title=f"Avatar de {user.name}", color=discord.Color.blue())
            if user.avatar:
                embed.set_image(url=user.avatar.url)
            else:
                embed.description = "Este usuario no tiene avatar personalizado."
            await ctx.send(embed=embed)
        except Exception as e:
            logger.error(f"Error in Avatar command: {e}", exc_info=True)
            await ctx.send(f"❌ Error: {str(e)}")

    creator_id_cache = None

    async def get_creator_mention(ctx):
        nonlocal creator_id_cache
        if Config.CREATOR_ID:
            return f"<@{Config.CREATOR_ID}>"
        if creator_id_cache is None:
            try:
                app_info = await bot.application_info()
                owner = app_info.team.owner if app_info.team else app_info.owner
                if owner:
                    creator_id_cache = owner.id
            except Exception as e:
                logger.warning(f"No se pudo obtener el creador del bot: {e}")
        if creator_id_cache:
            return f"<@{creator_id_cache}>"
        if ctx.guild:
            member = discord.utils.find(lambda m: m.name.lower() == "jdg124", ctx.guild.members)
            if member:
                return member.mention
        return "@jdg124"

    @bot.command()
    async def Help(ctx):
        creator_mention = await get_creator_mention(ctx)
        embed = discord.Embed(
            title="📋 Comandos Disponibles",
            description="Lista de comandos del bot Pana",
            color=discord.Color.green()
        )
        embed.add_field(
            name="General",
            value="`panaHola` - Saludo del bot\n"
                  "`panaSay <texto>` - El bot repite el texto\n"
                  "`panaPing <usuario> <cantidad> [mensaje]` - Menciona a un usuario\n"
                  "`panaAvatar [usuario]` - Muestra el avatar",
            inline=False
        )
        embed.add_field(
            name="IA",
            value="`panaIA <prompt>` - Pregunta a Gemini\n"
                  "`panaImage <prompt>` - Genera imagen con IA",
            inline=False
        )
        embed.add_field(
            name="Música",
            value="`panaPlay <canción>` - Reproduce música\n"
                  "`panaPause` - Pausa la música\n"
                  "`panaResume` - Reanuda la música\n"
                  "`panaStop` - Detiene la música\n"
                  "`panaPlayNext` - Salta a la siguiente canción\n"
                  "`panaJoin` - Une al bot al canal de voz\n"
                  "`panaLeave` - Desconecta el bot",
            inline=False
        )
        embed.add_field(
            name="Twitch",
            value="`panaTwitch [canal]` - Consulta el estado del stream en Twitch",
            inline=False
        )
        await ctx.send(content=f"🤖 Bot creado por {creator_mention}", embed=embed)