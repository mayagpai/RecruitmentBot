
import os
import discord
from discord.ext import commands
from discord.ui import View, Select, Button

TOKEN = os.getenv("TOKEN")

GUILD_ID = 1463523048144769097
TICKET_CHANNEL_ID = 1509828848571646083
SUPPORT_ROLE_ID = 1487536008621981726

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# -------------------- CLOSE BUTTON --------------------

class CloseButton(Button):
    def __init__(self):
        super().__init__(
            label="Close",
            style=discord.ButtonStyle.red,
            emoji="🔒"
        )

    async def callback(self, interaction: discord.Interaction):

        embed = discord.Embed(
            title="Ticket Closed",
            description="This ticket has been closed.",
            color=discord.Color.red()
        )

        await interaction.response.send_message(embed=embed)

        await interaction.channel.delete()

# -------------------- CLAIM BUTTON --------------------

class ClaimButton(Button):
    def __init__(self):
        super().__init__(
            label="Claim",
            style=discord.ButtonStyle.green,
            emoji="✅"
        )

    async def callback(self, interaction: discord.Interaction):

        embed = discord.Embed(
            description=f"{interaction.user.mention} has claimed this ticket.",
            color=discord.Color.green()
        )

        await interaction.response.send_message(embed=embed)

# -------------------- TICKET VIEW --------------------

class TicketButtons(View):
    def __init__(self):
        super().__init__(timeout=None)

        self.add_item(ClaimButton())
        self.add_item(CloseButton())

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
                description="Report someone"
            ),

            discord.SelectOption(
                label="Partnership",
                description="Partnership requests"
            )
        ]

        super().__init__(
            placeholder="Choose a ticket category...",
            options=options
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
                send_messages=True
            ),

            support_role: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True
            )
        }

        channel = await guild.create_text_channel(
            name=f"ticket-{user.name}",
            overwrites=overwrites
        )

        embed = discord.Embed(
            title="Support Ticket",
            description=(
                f"Welcome {user.mention}\n\n"
                f"Category: **{self.values[0]}**"
            ),
            color=discord.Color.blue()
        )

        embed.add_field(
            name="Support Team",
            value="Please wait for staff assistance.",
            inline=False
        )

        embed.set_footer(
            text="Police Support System"
        )

        await channel.send(
            content=f"{user.mention} <@&{SUPPORT_ROLE_ID}>",
            embed=embed,
            view=TicketButtons()
        )

        success = discord.Embed(
            description=f"✅ Ticket created: {channel.mention}",
            color=discord.Color.green()
        )

        await interaction.response.send_message(
            embed=success,
            ephemeral=True
        )

# -------------------- PANEL VIEW --------------------

class TicketPanel(View):
    def __init__(self):
        super().__init__(timeout=None)

        self.add_item(TicketDropdown())

# -------------------- READY EVENT --------------------

@bot.event
async def on_ready():

    print(f"Logged in as {bot.user}")

    bot.add_view(TicketPanel())
    bot.add_view(TicketButtons())

    guild = bot.get_guild(GUILD_ID)

    if guild is None:
        return

    channel = guild.get_channel(TICKET_CHANNEL_ID)

    if channel is None:
        return

    async for msg in channel.history(limit=10):

        if msg.author == bot.user:
            return

    embed = discord.Embed(
        title="Support Center",
        description=(
            "Need assistance?\n\n"
            "Select a category below to open a ticket."
        ),
        color=discord.Color.blue()
    )

    embed.set_image(
        url="https://i.imgur.com/8Km9tLL.png"
    )

    embed.set_footer(
        text="Police Modmail System"
    )

    await channel.send(
        embed=embed,
        view=TicketPanel()
    )

bot.run(TOKEN)
