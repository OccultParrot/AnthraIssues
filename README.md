# Anthra-Issues
AnthraIssues is a discord bot that helps users send bug reports to the developers of repositories.

## Installation
Clone the repo, and in your virtual environment run `pip install -r "requirements.txt"` to install the packages. 
Then, make a .env file in the root of the project and fill in the following information:
- `GITHUB_ACCESS_TOKEN` - GitHub personal access token with repository access
- `DISCORD_BOT_TOKEN` - Discord bot token from Discord Developer Portal
- `GUILD_ID` - Discord server ID where the bot will operate

Initally the application only knows two repositories, to add more look at [Configuration](#configuration).

Once you have filled in all the information, you can run the bot!
In your venv, run
```bash
python main.py
```

## Usage
After installation, users can interact with the bot using:
- `/report-bug` - Opens an interactive form to report bugs for any configured repository

The bot will guide users through selecting the affected repository and filling out bug details, then automatically create a GitHub issue with proper formatting and labels.

## Configuration
### Adding New Repositories
To add additional repositories for bug reporting, edit the `repositories` dictionary in `main.py`:
```python
repositories: Dict[str, Dict[str, str]] = {
    "Your-Repo-Name": {
        "description": "Brief description shown to users", 
        "owner": "github-username"
    }
}
```

## Features
- Interactive dropdown menu for repository selection
- Modal forms for detailed bug reporting
- Automatic GitHub issue creation with consistent formatting
- User validation to prevent unauthorized interactions
- Rich console logging for monitoring
- HTTP status code feedback with visual indicators

## Requirements
- Python 3.8+
- Discord bot permissions: Send Messages, Use Slash Commands
- GitHub repository write access for the provided token

## Troubleshooting
- Ensure your GitHub token has the necessary repository permissions
- Verify the bot has been invited to your Discord server with proper permissions
- Check that all environment variables are correctly set in your `.env` file
- Repository names in the config must match exact GitHub repository names

## License
This repository is under the MIT license, checkout [LICENSE](https://github.com/OccultParrot/AnthraIssues/blob/main/LICENSE) to read it
