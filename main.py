import json
import os
from typing import Tuple, Dict

import discord
import requests
from discord import app_commands, Client, Interaction
from discord._types import ClientT
from dotenv import load_dotenv
from rich.console import Console

load_dotenv()

console = Console()

# Add repositories and their metadata as needed.
repositories: Dict[str, Dict[str, str]] = {
    "AnthraIssues": {"description": "The bot for making bug reports.", "owner": "occultparrot"},
    "AnthraSheets": {"description": "The website for writing Anthrax Character Sheets.", "owner": "occultparrot"},
}


def post_issue(title: str, body: str, bug_category: str) -> Tuple[int, str]:
    """
    Posts an issue to the GitHub repository.
    
    TODO: ONCE BOT IS SET UP, PASS DISCORD USER OBJECT INSTEAD OF USERNAME STRING.
    
    :param bug_category: 
    :param username: The discord username of the user creating the issue. 
    :param title: The title of the issue.
    :param body: The body of the issue.
    :return: Status code of the POST request.
    """
    url = f"https://api.github.com/repos/{repositories[bug_category]["owner"]}/{bug_category}/issues"
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "Authorization": f"Bearer {os.getenv('GITHUB_ACCESS_TOKEN')}"
    }
    body = {
        "title": title,
        "body": body,
        "labels": ["generated"]
    }
    r = requests.post(url=url, headers=headers, json=body)

    try:
        data = r.json()
        return r.status_code, data.get("html_url", "Missing URL in response")
    except json.decoder.JSONDecodeError:
        console.print("[red]Failed to decode JSON response from GitHub API.[/red]")
        return r.status_code, "JSON Decode Error"


class ReportBugView(discord.ui.View):
    original_interaction: Interaction = None

    def __init__(self):
        super().__init__(timeout=None)
        dropdown = ReportBugDropdown()
        self.add_item(dropdown)

    def set_original_interaction(self, interaction: Interaction):
        self.original_interaction = interaction
        for item in self.children:
            if isinstance(item, ReportBugDropdown):
                item.original_interaction = interaction


class ReportBugDropdown(discord.ui.Select):
    original_interaction: Interaction = None

    def __init__(self):
        options = [
            discord.SelectOption(label=repo, description=meta_data["description"]) for repo, meta_data in
            repositories.items()
        ]
        super().__init__(placeholder="Select where the bug is...", min_values=1, max_values=1, options=options)

    async def callback(self, interaction: Interaction[ClientT], /) -> None:
        print(interaction.user.id)
        print(self.original_interaction.user.id)
        if interaction.user.id != self.original_interaction.user.id:
            await interaction.response.send_message("This dropdown isn't for you!", ephemeral=True)
            return

        modal = ReportBugModal()
        modal.bug_category = self.values[0]
        modal.original_interaction = self.original_interaction
        await interaction.response.send_modal(modal)


class ReportBugModal(discord.ui.Modal, title="Report a Bug"):
    bug_category: str = None
    original_interaction: Interaction = None

    description = discord.ui.TextInput(
        label="Describe the bug",
        placeholder="Please describe the bug you encountered...",
        style=discord.TextStyle.long,
        required=True,
        max_length=2000,
        min_length=100
    )
    steps_to_reproduce = discord.ui.TextInput(
        label="Steps to Reproduce (Optional)",
        placeholder="If applicable, please list the steps to reproduce the bug...",
        style=discord.TextStyle.long,
        required=False,
        max_length=2000
    )

    def __int__(self):
        super().__init__()

    async def on_submit(self, interaction: Interaction[ClientT], /) -> None:
        await bug_report_callback(self.original_interaction, self.description.value, self.steps_to_reproduce.value,
                                  self.bug_category)
        await interaction.response.defer(ephemeral=True)

    async def on_error(self, interaction: Interaction[ClientT], error: Exception, /) -> None:
        await interaction.response.send_message(
            "An error occurred while submitting the bug report! Guess you have another bug to report :skull:",
            ephemeral=True)
        console.print(f"[red]{error}")


class AnthraIssues(Client):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)
        try:
            self.__GUILD_ID = discord.Object(int(os.getenv("GUILD_ID")))
        except TypeError:
            print("No GUILD_ID found in environment variables.")
            exit(1)

    async def setup_hook(self) -> None:
        self.tree.copy_global_to(guild=self.__GUILD_ID)
        await self.tree.sync(guild=self.__GUILD_ID)


client = AnthraIssues()


@client.event
async def on_ready():
    console.print(f"[green]Logged in as {client.user.name} | ({client.user.id})[/green]")
    console.rule()


async def bug_report_callback(interaction: discord.Interaction, bug_description: str, steps_to_reproduce: str,
                              bug_category: str):
    body = f"""**Description:**

{bug_description}

**Steps to Reproduce:**

{steps_to_reproduce if steps_to_reproduce else 'N/A'}

*Reported by {interaction.user.name} ({interaction.user.id})*

*Timestamp*: {interaction.created_at.date()} at {interaction.created_at.time()} UTC"""

    print(body)

    status_code, issue_url = post_issue(
        bug_category=bug_category,
        title=f"Bug Report from {interaction.user.name}",
        body=body
    )
    console.print(
        f"[blue]User {interaction.user.name} submitted a bug report.\nStatus Code: {status_code}, Issue URL: {issue_url}[/blue]")

    embed = discord.Embed(title="Submitted Bug Report")
    embed.add_field(name="Status Code", value=str(status_code), inline=False)
    embed.set_image(url=f'https://http.cat/{status_code}')
    if status_code == 201:
        embed.add_field(name="Issue URL", value=issue_url, inline=False)
        embed.colour = discord.Color.green()
        embed.description = "Thank you for your report! The developers will look into it as soon as possible."
    else:
        embed.colour = discord.Color.red()
        embed.description = "There was an error submitting your report. Please try again later."

    original_response = await interaction.original_response()
    await original_response.edit(embed=embed, view=None)


@client.tree.command(name="report-bug", description="Reports a bug to the developers.")
async def report_bug(interaction: discord.Interaction):
    view = ReportBugView()
    view.set_original_interaction(interaction)
    await interaction.response.send_message(view=view, embed=discord.Embed(title="Report a Bug",
                                                                           description="Please select the application that the bug is in, and fill out the form."))


client.run(os.getenv("DISCORD_BOT_TOKEN"))
