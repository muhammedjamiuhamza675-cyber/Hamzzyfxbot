# HAMZZYFX Bot

A Telegram trading bot and Mini App with per-user MT5 account data, MetaApi Cloud connectivity, signal analysis, risk controls, admin-granted Premium, news, settings and optional neural voice. The bot does not connect to Quotex or a local MT5 terminal.

## Included

- Telegram bot and FastAPI Mini App served together by `main.py`.
- MetaApi Cloud SDK adapter (`trader.py`) for MT5 account connection, candles, prices, positions and orders. Each user links their own MT5 account in their MT5 account area. MetaApi credentials are read from Railway Variables only (`METAAPI_TOKEN` and `METAAPI_ACCOUNT_ID`); they are never collected in Telegram chat.
- SQLite database with user-scoped encrypted MT5 credentials, signals, settings, subscription records, trading modes and journal.
- Live account balance and equity come from that user's connected MT5 account. The Mini App dashboard and Telegram `/status` read the same live account data; Prop rule percentages use the saved starting MT5 balance, and daily loss uses equity at the selected firm's reset time.
- Dark purple and gold Mini App using TradingView Lightweight Charts.
- Signal review and confirmation flow before execution; Admin enablement and configured risk checks still apply.
- MetaApi account type and trade permission are normalized before Real orders. Live orders are matched to a new position by a unique client ID, then the requested SL and TP are verified; if protection is missing, the bot sends a close request and reports the result.
- Optional Edge TTS voice alerts. Voice is OFF by default per user.
- Premium access granted by the Main Admin. Self-service checkout is disabled. Stripe, Paystack and trial access are not included.

## Deploy on Railway

1. Push the project to a private or public GitHub repository. Create a Railway project and deploy from that repository. The included Dockerfile installs ffmpeg and Python dependencies.
2. Set these application variables in Railway: `TELEGRAM_BOT_TOKEN`, `ADMIN_ID`, `WEBAPP_URL`, `DATABASE_URL`, `METAAPI_TOKEN`, `METAAPI_ACCOUNT_ID`. `WEBAPP_URL` is the HTTPS domain generated in Railway. `DATABASE_URL` may be left blank; this build's existing data layer uses SQLite and does not support PostgreSQL URLs.
3. Add a Railway Volume mounted at `/data`. The Docker image sets `DATA_DIR=/data`, so SQLite records survive restarts and redeploys. Keep one replica because this configuration uses one Railway process for execution.
4. Open Railway's service settings, generate a public domain, then paste that full HTTPS URL as `WEBAPP_URL` and redeploy. Set the bot's Telegram Mini App URL through BotFather using that domain. The bot also registers it as its menu button after startup.
5. Start a Telegram chat with the bot and send `/start`. The Main Admin ID is the only ID read from `.env.example`; it controls global administration.
6. Set `METAAPI_TOKEN` and `METAAPI_ACCOUNT_ID` in Railway Variables and redeploy. The bot reads the MetaApi token from the environment and does not ask for it in chat. Each paid user saves their own MT5 login, password, server, and MetaApi Account ID in the account page; the app stores the password encrypted and shows configuration saved before it attempts to read live broker data.
7. Enable live trading in Admin only after verifying the correct account, risk limits, symbol mapping, spread, SL and TP. Live orders can lose money. Test on a broker demo account first.

### Railway domain and health check

`WEBAPP_URL` must be the service's public HTTPS domain, for example `https://your-service.up.railway.app` (use your actual generated domain). The server reads Railway's `PORT` variable and exposes `/health`. `railway.json` configures the Docker build and health check. `Procfile` is included as a worker command for platforms that use Procfiles.

## MetaApi and account setup

- Set both `METAAPI_TOKEN` and `METAAPI_ACCOUNT_ID` in Railway Variables. The Admin Panel check only confirms that both variables exist and displays masked values; it makes no MetaApi API request.
- Paid users save their own MT5 login, password, server, MetaApi account ID, and nickname from Mini App → Accounts. Credentials are encrypted at rest and scoped to the Telegram user. Saving does not verify that MetaApi can connect.
- This build currently supports one saved MT5 account per user. Multiple-account management and active-account switching are not included yet.

## Prop analysis and balance source

- Connecting MT5 is required before setting a Prop profile. The app does not accept a typed account size as the baseline; it reads the connected MT5 balance at confirmation. The current balance/equity shown afterward refresh from the same account, while the initial balance remains fixed for percentage targets and static maximum-loss rules.
- Daily-loss calculations use day-start equity and the reset hour/timezone stored in the selected firm rule. Firm templates can be edited by the Main Admin; verify the template against the exact challenge or funded terms purchased, because firm rules can vary or change.
- Prop status reports target progress, daily/max loss remaining, best-day consistency, payout-day/gap checks, and a payout eligibility estimate. The payout button only records a request the user has already submitted to the firm; it does not withdraw funds or confirm a payout with the firm.
- A Prop warning blocks new entries while the rule threshold is approached. It does not automatically close an open trade. Configured `close_before` news rules can close a Prop position before a listed event; unavailable or stale news feeds fail open and show a warning.
- In Signal Mode, the Mini App's manual order form requires a review and confirmation, then still passes the order through MT5 connection, symbol, price, spread, risk, stop-loss/take-profit and Prop checks.

MetaApi Cloud is an external service and may require an active MetaApi subscription or account deployment credits. Do not put real credentials in GitHub. `DATABASE_URL` only accepts a SQLite URL in this release. Attach a persistent volume at `/data`; a Railway PostgreSQL URL will be rejected rather than silently ignored.

## Copy Trade confirmation

Send a signal such as `BUY XAUUSD @ 2650 SL 2640 TP 2670` or use `/copytrade`. The bot displays the signal details and asks which account mode to use, then asks for risk and a final confirmation. It validates signal direction, account availability, news/safety rules, SL/TP, risk and Admin trading controls before it submits an order through MetaApi. Cancel at any stage to submit no trade.

Manual Telegram signals run on exactly one selected mode per request. `/execute` and `/copytrade` require Admin Signal Mode. The Mini App also has a manual order form while Signal Mode is active. Orders still need an active subscription and account access and pass broker checks; a daily-loss unlock is applied only after the user confirms it.

## Voice

Voice is optional and defaults to OFF. Users control it with `/voice on`, `/voice off`, or `/voice sample`; the Mini App also has a Voice setting. When enabled, the bot sends the normal text and an Edge TTS voice note; connected Mini App sessions can receive WebSocket voice notification text and read it using browser speech synthesis. `voice.py` uses the free Edge TTS neural voice (`en-US-ChristopherNeural`, +20%) and pydub/ffmpeg to convert output to Telegram-compatible OGG/Opus. Docker installs ffmpeg. On a local machine, install FFmpeg and make sure its executable is on `PATH`. Edge TTS requires internet access at synthesis time.

Two sample voice recordings are included in `assets/voice/`. The live voice output is generated on demand and cached in memory; no paid voice API key is required.

## Payment behavior

Premium is Main Admin-granted only through `/grant <Telegram ID or @username> [days]` or the Admin keyboard. The plan page is informational; self-service payment is disabled. Stripe and Paystack are not included.

## Safety and operation

- Auto orders are disabled by default. Admin must enable them.
- Every submitted order requires a Stop Loss and Take Profit. Core signal scoring works independently of optional AI.
- Prop rules and loss guards are configurable, but no software can guarantee a funded account will pass or avoid losses.
- `/disabletrading` is the Telegram emergency stop. Confirm platform and broker state before resuming after an interruption.
- Broker depth is reported unavailable when MetaApi does not expose it; the bot does not fabricate an order book.
- Finnhub headlines and the calendar backup are optional. The news filter is OFF by default and fails open if providers are unavailable.

## Commands

Start with `/start` and `/menu`. Common commands include `/signals`, `/signal`, `/execute`, `/copytrade`, `/trading`, `/positions`, `/news`, `/teacher`, `/premium`, `/subscribe`, `/voice`, `/app`, and `/help`. Main Admin controls include `/admin`, `/grant`, `/enabletrading`, `/autotrade`, and `/disabletrading`. Configure MetaApi through Railway Variables.

## Local checks

```powershell
python -m venv .venv
. .venv/Scripts/Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pytest
python -m compileall -q .
```

Never commit `.env`, API keys, Telegram tokens, MT5 credentials or a production SQLite database. `.env.example` contains placeholders only.
# Realistic backtest mode

The Mini App backtest compares the same CORE signals in two runs: **Ideal** (zero execution costs) and **Realistic** (spread, commission, directional overnight swap, slippage, and delayed fills). Results include win rate, net profit in R, maximum drawdown in R, and profit factor.

When the broker candle feed supplies spread values, the replay uses the spread from each candle. If it does not, the replay estimates spread from UTC session and candle volatility and labels those trades as estimated. 5m/15m/30m entry replays also require a closed H1 confirmation candle; the H1 candle is never read before its close.

Open **AI learning assistant → Quick tools → Realistic cost inputs for this symbol** to set round-turn commission per lot, long and short swap per lot per overnight, slippage in pips, fill latency (500–2000 ms), and pip value per lot. Inputs are remembered separately for each selected symbol in the current Mini App session. Commission and swap are account-currency amounts; pip value converts them to R for comparison. Set them to match your broker’s contract specifications. Defaults are assumptions, not a broker quote.

The historical candle interval limits latency precision: with 5m or 15m candles, a configured delay of 500–2000 ms is filled at the next candle open after that delay, so the simulated wait can be much longer than the configured milliseconds. Swap schedules may include broker-specific triple-swap days and are not inferred unless your broker data/configuration supplies them. Backtests are estimates, not guarantees, and must not be treated as live execution tests.

## Current scope limits

The new Settings page saves per-user preferences. The Telegram menus use inline buttons, the Grant Premium action is available to the Main Admin, and the Mini App includes an Analyzing view. This release still has one broker account slot per user; multi-account CRUD and account-type switching are not implemented. Master/follower copy execution, live chat trading, and an end-to-end click-through audit of every bot and Mini App control are also not complete. Broker connectivity and live order execution were not tested against a connected MetaApi account.
