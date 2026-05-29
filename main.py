
import os
import discord
from discord.ext import commands
from discord.ui import View, Select, Button

TOKEN = "MTUwOTEyOTc4NjQzMjI5NTAxMg.GY_A9e.0NxKPxYo11t7DJQfymvBo11mFUso8aLYuhFc84"

SUPPORT_ROLE_ID = 1487536044718166026

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

open_tickets = {}

# CLOSE BUTTON
class CloseTicket(View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Close Ticket",
        style=discord.ButtonStyle.red
    )
    async def close_ticket(self, interaction: discord.Interaction, button: Button):

        for user_id, channel_id in list(open_tickets.items()):

            if channel_id == interaction.channel.id:
                del open_tickets[user_id]

        embed = discord.Embed(
            title="Ticket Closed",
            description="This support ticket has been closed.",
            color=discord.Color.red()
        )

        await interaction.response.send_message(
            embed=embed
        )

        await interaction.channel.delete()

# DROPDOWN
class TicketSelect(Select):
    def __init__(self):

        options = [

            discord.SelectOption(
                label="General Support",
                description="General help/support"
            ),

            discord.SelectOption(
                label="Recruitment Support",
                description="Recruitment assistance"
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
            placeholder="Select a support category...",
            min_values=1,
            max_values=1,
            options=options
        )

    async def callback(self, interaction: discord.Interaction):

        await interaction.response.defer(ephemeral=True)

        user = interaction.user
        guild = interaction.guild

        # CHECK EXISTING TICKET
        if user.id in open_tickets:

            embed = discord.Embed(
                description="❌ You already have an open ticket.",
                color=discord.Color.red()
            )

            await interaction.followup.send(
                embed=embed,
                ephemeral=True
            )

            return

        support_role = guild.get_role(SUPPORT_ROLE_ID)

        if support_role is None:

            embed = discord.Embed(
                description="❌ Invalid support role ID.",
                color=discord.Color.red()
            )

            await interaction.followup.send(
                embed=embed,
                ephemeral=True
            )

            return

        # CHANNEL PERMISSIONS
        overwrites = {

            guild.default_role: discord.PermissionOverwrite(
                view_channel=False
            ),

            support_role: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True
            )
        }

        # CREATE STAFF CHANNEL
        channel = await guild.create_text_channel(
            name=f"ticket-{user.name}",
            overwrites=overwrites
        )

        open_tickets[user.id] = channel.id

        # STAFF EMBED
        staff_embed = discord.Embed(
            title="New Support Ticket",
            description=(
                f"**User:** {user.mention}\n"
                f"**Category:** {self.values[0]}"
            ),
            color=discord.Color.blue()
        )

        await channel.send(
            embed=staff_embed,
            view=CloseTicket()
        )

        # USER DM EMBED
        dm_embed = discord.Embed(
            title="Ticket Opened",
            description=(
                "Your support ticket has been successfully opened.\n\n"
                "Please explain your issue in detail."
            ),
            color=discord.Color.green()
        )

        dm_embed.add_field(
            name="Selected Category",
            value=self.values[0],
            inline=False
        )

        try:

            await user.send(embed=dm_embed)

        except:

            fail_embed = discord.Embed(
                description="❌ I could not DM you. Enable your DMs.",
                color=discord.Color.red()
            )

            await interaction.followup.send(
                embed=fail_embed,
                ephemeral=True
            )

            return

        # SUCCESS MESSAGE
        success_embed = discord.Embed(
            description="✅ Ticket opened successfully. Check your DMs.",
            color=discord.Color.green()
        )

        await interaction.followup.send(
            embed=success_embed,
            ephemeral=True
        )

# VIEW
class TicketView(View):
    def __init__(self):
        super().__init__(timeout=None)

        self.add_item(TicketSelect())

# PANEL COMMAND
@bot.command()
async def ticketpanel(ctx):

    embed = discord.Embed(
        title="Support Center",
        description=(
            "Need assistance?\n\n"
            "Select a category below to open a support ticket."
        ),
        color=discord.Color.blue()
    )

    await ctx.send(
        embed=embed,
        view=TicketView()
    )

# MODMAIL SYSTEM
@bot.event
async def on_message(message):

    if message.author.bot:
        return

    # USER DM -> STAFF CHANNEL
    if isinstance(message.channel, discord.DMChannel):

        if message.author.id in open_tickets:

            channel_id = open_tickets[message.author.id]

            channel = bot.get_channel(channel_id)

            if channel:

                embed = discord.Embed(
                    description=message.content,
                    color=discord.Color.green()
                )

                embed.set_author(
                    name=str(message.author),
                    icon_url=message.author.display_avatar.url
                )

                await channel.send(embed=embed)

    # STAFF -> USER DM
    else:

        if message.channel.name.startswith("ticket-"):

            for user_id, channel_id in open_tickets.items():

                if channel_id == message.channel.id:

                    user = await bot.fetch_user(user_id)

                    embed = discord.Embed(
                        description=message.content,
                        color=discord.Color.blurple()
                    )

                    embed.set_author(
                        name=f"Support Reply - {message.author}",
                        icon_url=message.author.display_avatar.url
                    )

                    try:
                        await user.send(embed=embed)

                    except:
                        pass

    await bot.process_commands(message)

# READY EVENT
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

bot.run(TOKEN)
