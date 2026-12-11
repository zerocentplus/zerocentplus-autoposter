import os
import re
import time
import random
import requests
import tweepy

# შემთხვევითი პაუზა (0-დან 25 წუთამდე), რომ დრო არასდროს იყოს ფიქსირებული
time.sleep(random.randint(10, 1500))

s = chr(47)
SITE_URL = "https:" + s + s + "zerocentplus" + ".framer.website" + s
IMAGE_PATH = "banner.png"

# გლობალური (ინგლისურენოვანი) საგანმანათლებლო პოსტები
POSTS = [
    f"Security Check: Before connecting your wallet to any new cloud miner, faucet, or airdrop site, scan the URL for drainer red flags and audit your active token delegates.\n\nNon-custodial Web3 security & recovery suite:\n{SITE_URL}",
    f"Solana Wallet Hygiene: Most active wallets have locked SOL sitting inside empty SPL & Token-2022 accounts. Safely close zero-balance accounts and burn spam tokens without giving up custody:\n\n{SITE_URL}",
    f"AI Agent Security: Testing automated on-chain payments? Always enforce deterministic per-tx spend caps, session budgets, merchant allowlists, and an instant owner kill-switch:\n\n{SITE_URL}",
    f"Protect your assets: Revoke outdated third-party spending approvals (Delegates) and clean up dust balances in one click.\n\nExplore open-source guardrails:\n{SITE_URL}",
    f"Trust is earned. Verify everything. Audit your wallet permissions, test payment guardrails, and reclaim locked network rent:\n\n{SITE_URL}"
]

caption = random.choice(POSTS)
report_lines = []

def is_allowed_target(target_name):
    # გამორიცხავს რუსულ ასოებს (კირილიცას) და რუსულ დომენებს/სახელებს
    if re.search(r'[а-яА-ЯёЁ]', target_name):
        return False
    blocked = ['.ru', 'russia', 'moscow', 'rus_', '_ru']
    return not any(b in target_name.lower() for b in blocked)

# 1. Telegram არხები და ჯგუფები (შეგიძლიათ ჩასვათ რამდენიმე ID მძიმით გამოყოფილი)
tg_token = os.getenv("TG_BOT_TOKEN")
tg_targets = os.getenv("TG_CHAT_IDS", "")
my_personal_id = os.getenv("MY_PERSONAL_ID")

if tg_token and tg_targets:
    tg_url = "https:" + s + s + "api.telegram.org" + s + "bot" + tg_token + s + "sendPhoto"
    for chat_id in tg_targets.split(","):
        chat_id = chat_id.strip()
        if chat_id and is_allowed_target(chat_id):
            with open(IMAGE_PATH, "rb") as img:
                res = requests.post(tg_url, data={"chat_id": chat_id, "caption": caption}, files={"photo": img})
                if res.status_code == 200:
                    report_lines.append(f"✅ Telegram: {chat_id}")
                else:
                    report_lines.append(f"❌ Telegram ({chat_id}): {res.text[:60]}")

# 2. Discord გლობალური Webhooks
discord_webhooks = os.getenv("DISCORD_WEBHOOKS", "")
if discord_webhooks:
    for idx, wh in enumerate(discord_webhooks.split(","), 1):
        wh = wh.strip()
        if wh and is_allowed_target(wh):
            with open(IMAGE_PATH, "rb") as img:
                res = requests.post(wh, data={"content": caption}, files={"file": ("banner.png", img, "image/png")})
                if res.status_code in [200, 204]:
                    report_lines.append(f"✅ Discord Server #{idx}")

# 3. X (Twitter) Global Feed
x_key = os.getenv("X_API_KEY")
if x_key:
    try:
        auth = tweepy.OAuth1UserHandler(
            x_key, os.getenv("X_API_SECRET"),
            os.getenv("X_ACCESS_TOKEN"), os.getenv("X_ACCESS_SECRET")
        )
        api_v1 = tweepy.API(auth)
        client_v2 = tweepy.Client(
            consumer_key=x_key, consumer_secret=os.getenv("X_API_SECRET"),
            access_token=os.getenv("X_ACCESS_TOKEN"), access_token_secret=os.getenv("X_ACCESS_SECRET")
        )
        media = api_v1.media_upload(filename=IMAGE_PATH)
        tw = client_v2.create_tweet(text=caption, media_ids=[media.media_id])
        report_lines.append(f"✅ X (Twitter): https://x.com{tw.data['id']}")
    except Exception as e:
        report_lines.append(f"❌ X Error: {str(e)[:60]}")

# 4. პირადი შეტყობინების (ანგარიშის) გამოგზავნა თქვენს Telegram-ზე
if tg_token and my_personal_id:
    summary = "📢 ZeroCentPlus Auto-Post Report:\n\n" + ("\n".join(report_lines) if report_lines else "No targets configured.")
    msg_url = "https:" + s + s + "api.telegram.org" + s + "bot" + tg_token + s + "sendMessage"
    requests.post(msg_url, data={"chat_id": my_personal_id, "text": summary})
