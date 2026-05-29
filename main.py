
import os
import discord
from discord.ext import commands
from discord.ui import View, Select

TOKEN = os.getenv("TOKEN")

GUILD_ID = 1463523048144769097
PANEL_CHANNEL_ID = 1509828848571646083
SUPPORT_ROLE_ID = 1487536008621981726

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# -------------------- TICKET BUTTONS --------------------

class TicketButtons(View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Claim",
        style=discord.ButtonStyle.green,
        emoji="✅",
        custom_id="claim_ticket"
    )
    async def claim_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):

        embed = discord.Embed(
            description=f"✅ {interaction.user.mention} has claimed this ticket.",
            color=discord.Color.green()
        )

        await interaction.response.send_message(embed=embed)

    @discord.ui.button(
        label="Close",
        style=discord.ButtonStyle.red,
        emoji="🔒",
        custom_id="close_ticket"
    )
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):

        embed = discord.Embed(
            description="🔒 Closing ticket...",
            color=discord.Color.red()
        )

        await interaction.response.send_message(embed=embed)

        await interaction.channel.delete()

# -------------------- DROPDOWN --------------------

class TicketDropdown(Select):
    def __init__(self):

        options = [

            discord.SelectOption(
                label="General Support",
                description="General assistance"
            ),

            discord.SelectOption(
                label="Recruitment Support",
                description="Recruitment help"
            ),

            discord.SelectOption(
                label="Report Player",
                description="Report a player"
            ),

            discord.SelectOption(
                label="Partnership",
                description="Partnership requests"
            )
        ]

        super().__init__(
            placeholder="Select a ticket category...",
            min_values=1,
            max_values=1,
            options=options,
            custom_id="ticket_dropdown"
        )

    async def callback(self, interaction: discord.Interaction):

        guild = interaction.guild
        user = interaction.user

        support_role = guild.get_role(SUPPORT_ROLE_ID)

        overwrites = {

            guild.default_role: discord.PermissionOverwrite(
                view_channel=False
            ),

            user: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True
            ),

            support_role: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True
            )
        }

        channel = await guild.create_text_channel(
            name=f"ticket-{user.name}",
            overwrites=overwrites
        )

        ticket_embed = discord.Embed(
            title="Support Ticket",
            description=(
                f"Welcome {user.mention}\n\n"
                f"📂 Category: **{self.values[0]}**\n\n"
                f"Please explain your issue and wait for staff."
            ),
            color=discord.Color.blue()
        )

        ticket_embed.add_field(
            name="Support Information",
            value=(
                "✅ Staff will assist shortly.\n"
                "✅ Use the buttons below to manage the ticket."
            ),
            inline=False
        )

        ticket_embed.set_thumbnail(
            url=user.display_avatar.url
        )

        ticket_embed.set_footer(
            text="Police Modmail System"
        )

        await channel.send(
            content=f"{user.mention} <@&{SUPPORT_ROLE_ID}>",
            embed=ticket_embed,
            view=TicketButtons()
        )

        success_embed = discord.Embed(
            description=f"✅ Ticket created: {channel.mention}",
            color=discord.Color.green()
        )

        await interaction.response.send_message(
            embed=success_embed,
            ephemeral=True
        )

# -------------------- PANEL VIEW --------------------

class TicketPanel(View):
    def __init__(self):
        super().__init__(timeout=None)

        self.add_item(TicketDropdown())

# -------------------- DELETE ALL COMMAND --------------------

@bot.command()
@commands.has_permissions(administrator=True)
async def deleteall(ctx):

    deleted = 0

    for channel in ctx.guild.channels:

        if channel.name.startswith("ticket-"):

            await channel.delete()
            deleted += 1

    embed = discord.Embed(
        description=f"✅ Deleted {deleted} ticket channels.",
        color=discord.Color.red()
    )

    await ctx.send(embed=embed)

# -------------------- READY EVENT --------------------

@bot.event
async def on_ready():

    print(f"Logged in as {bot.user}")

    bot.add_view(TicketPanel())
    bot.add_view(TicketButtons())

    guild = bot.get_guild(GUILD_ID)

    if guild is None:
        return

    channel = guild.get_channel(PANEL_CHANNEL_ID)

    if channel is None:
        return

    # Prevent duplicate panels
    async for msg in channel.history(limit=10):

        if msg.author == bot.user:
            return

    panel_embed = discord.Embed(
        title="Support Center",
        description=(
            "Need assistance?\n\n"
            "Select a category below to open a support ticket."
        ),
        color=discord.Color.blue()
    )

    panel_embed.add_field(
        name="Available Categories",
        value=(
            "• General Support\n"
            "• Recruitment Support\n"
            "• Reports\n"
            "• Partnerships"
        ),
        inline=False
    )

    panel_embed.set_footer(
        text="Police Support System"
    )

    await channel.send(
        embed=panel_embed,
        view=TicketPanel()
    )

bot.run(TOKEN)