# RustChain Telegram Bot

Telegram bot to check RustChain wallet balance and miner status.

## Commands

| Command | Description |
|---------|-------------|
| `/balance <wallet>` | Check RTC balance for a wallet |
| `/miners` | List active miners |
| `/epoch` | Current epoch info |
| `/price` | RTC reference rate ($0.10) |
| `/help` | Show commands |

## Deploy

### Railway (Recommended)

1. Create bot via [@BotFather](https://t.me/BotFather)
2. Get your bot token
3. Deploy to Railway: `railway login && railway init`
4. Set env vars: `BOT_TOKEN`, `NODE_URL` (defaults to `https://50.28.86.131`)
5. Deploy

### Fly.io

```bash
fly launch
fly secrets set BOT_TOKEN=your_token
fly deploy
```

### Systemd

```bash
pip install -r requirements.txt
BOT_TOKEN=your_token NODE_URL=https://50.28.86.131 python3 bot.py
```

## Environment Variables

- `BOT_TOKEN` - Telegram bot token from @BotFather (required)
- `NODE_URL` - RustChain node URL (default: `https://50.28.86.131`)

## Rate Limiting

1 request per 5 seconds per user to prevent abuse.

## License

MIT
