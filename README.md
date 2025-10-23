Anti-Nuke-System-Discord

A robust Python-based Discord bot designed to protect your server from nuking, raiding, or wizzing attacks. It monitors suspicious activities, enforces limits on administrative actions, and automatically revokes permissions from malicious users. Built with discord.py for easy setup and customization.
Features

Anti-Raid Protection: Detects and prevents mass bans, kicks, channel creations/deletions, and role modifications.
Whitelist System: Allow trusted users (e.g., admins) to bypass restrictions.
Blacklist System: Automatically ban or remove roles from known offenders.
Logging: Records all suspicious actions in a dedicated channel for review.
Recovery Tools: Restore deleted channels/roles or unban members after an attack (optional feature).
Customizable Limits: Set thresholds for actions (e.g., max 5 bans per minute).
Slash Commands: Modern Discord interactions for easy management (e.g., /whitelist add @user).
Open-Source: Fully customizable and free to use.

Requirements

Python 3.8+
Discord Bot Token (create one at Discord Developer Portal)
Libraries: discord.py, asyncio (install via pip)