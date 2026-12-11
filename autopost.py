import os
import re
import time
import random
import smtplib
from email.message import EmailMessage
import requests
import tweepy

# შემთხვევითი პაუზა (1-დან 25 წუთამდე), რომ დრო არასდროს იყოს ფიქსირებული
time.sleep(random.randint(60, 1500))

s = chr(47)
SITE_URL = "https:" + s + s + "zerocentplus" + ".framer.website" + s
PROTON_EMAIL = "zerocentplus@proton.me"
IMAGE_PATH = "banner.png"

POSTS = [
    {
        "title": "How to Audit Wallet Permissions & Spot Fake Cloud Miners in Web3",
        "text": f"Security Check: Before connecting your wallet to any new cloud miner, faucet, or airdrop site, scan the URL for drainer red flags and audit your active token delegates.\n\nNon-custodial Web3 security & recovery suite:\n{SITE_URL}"
    },
    {
        "title": "Reclaiming Locked SOL Rent from Empty SPL & Token-2022 Accounts",
        "text": f"Solana Wallet Hygiene: Most active wallets have locked SOL sitting inside empty SPL & Token-2022 accounts. Safely close zero-balance accounts and burn spam tokens without giving up custody:\n\n{SITE_URL}"
    },
    {
        "title": "Deterministic On-Chain Guardrails for Autonomous AI Agent Payments",
        "text": f"AI Agent Security: Testing automated on-chain payments? Always enforce deterministic per-tx spend caps, session budgets, merchant allowlists, and an instant owner kill-switch:\n\n{SITE_URL}"
    },
    {
        "title": "Web3 Wallet Hygiene: Revoking Outdated Delegates & Cleaning Dust",
        "text": f"Protect your assets: Revoke outdated third-party spending approvals (Delegates) and clean up dust balances in one click.\n\nExplore open-source guardrails:\n{SITE_URL}"
    }
]

selected = random.choice(POSTS)
caption = selected["text"]
title = selected["title"]
report_lines = []

def is_allowed_target(target_name):
    if re.search(r'[а-яА-ЯёЁ]', target_name):
        return False
    blocked = ['.ru', 'russia', 'moscow', 'rus_', '_ru']
    return not any(b in target_name.lower() for b in blocked)

# 1. X (Twitter)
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
        report_lines.append("X (Twitter): https:" + s + s + "x.com" + s + "i" + s + "status" + s + str(tw.data['id']))
    except Exception as e:
        report_lines.append(f"X Error: {str(e)[:80]}")

# 2. Bluesky (bsky.app)
bsky_handle = os.getenv("BSKY_HANDLE")
bsky_pass = os.getenv("BSKY_APP_PASSWORD")
if bsky_handle and bsky_pass:
    try:
        bsky_base = "https:" + s + s + "bsky.social" + s + "xrpc" + s
        sess = requests.post(bsky_base + "com.atproto.server.createSession", json={"identifier": bsky_handle, "password": bsky_pass}).json()
        token = sess["accessJwt"]
        did = sess["did"]
        with open(IMAGE_PATH, "rb") as img:
            blob_res = requests.post(bsky_base + "com.atproto.repo.uploadBlob", headers={"Authorization": f"Bearer {token}", "Content-Type": "image/png"}, data=img.read()).json()
        record = {
            "$type": "app.bsky.feed.post",
            "text": caption,
            "createdAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "embed": {"$type": "app.bsky.embed.images", "images": [{"alt": "ZeroCentPlus Web3 Security Suite", "image": blob_res["blob"]}]}
        }
        res = requests.post(bsky_base + "com.atproto.repo.createRecord", headers={"Authorization": f"Bearer {token}"}, json={"repo": did, "collection": "app.bsky.feed.post", "record": record}).json()
        rkey = res["uri"].split(s)[-1]
        report_lines.append("Bluesky: https:" + s + s + "bsky.app" + s + "profile" + s + bsky_handle + s + "post" + s + rkey)
    except Exception as e:
        report_lines.append(f"Bluesky Error: {str(e)[:80]}")

# 3. Mastodon (Infosec / Web3)
masto_token = os.getenv("MASTODON_TOKEN")
masto_instance = os.getenv("MASTODON_INSTANCE", "infosec.exchange")
if masto_token and is_allowed_target(masto_instance):
    try:
        m_base = "https:" + s + s + masto_instance + s + "api" + s
        headers = {"Authorization": f"Bearer {masto_token}"}
        with open(IMAGE_PATH, "rb") as img:
            m_res = requests.post(m_base + "v2/media", headers=headers, files={"file": img}).json()
        st_res = requests.post(m_base + "v1/statuses", headers=headers, json={"status": caption, "media_ids": [m_res["id"]]}).json()
        report_lines.append(f"Mastodon ({masto_instance}): {st_res.get('url', 'Published')}")
    except Exception as e:
        report_lines.append(f"Mastodon Error: {str(e)[:80]}")

# 4. Discord Webhooks
discord_webhooks = os.getenv("DISCORD_WEBHOOKS", "")
if discord_webhooks:
    for idx, wh in enumerate(discord_webhooks.split(","), 1):
        wh = wh.strip()
        if wh and is_allowed_target(wh):
            with open(IMAGE_PATH, "rb") as img:
                res = requests.post(wh, data={"content": caption}, files={"file": ("banner.png", img, "image/png")})
                if res.status_code in [200, 204]:
                    report_lines.append(f"Discord Server #{idx}: Published")

# 5. Dev.to (SEO სტატიები Google-ისთვის)
devto_key = os.getenv("DEVTO_API_KEY")
if devto_key:
    try:
        dev_url = "https:" + s + s + "dev.to" + s + "api" + s + "articles"
        article = {
            "article": {
                "title": f"{title} ({int(time.time()) % 1000})",
                "published": True,
                "body_markdown": f"{caption}\n\n### Key Capabilities\n- Non-custodial SPL & Token-2022 rent recovery\n- Anti-scam & fake miner URL scanner\n- Deterministic AI agent payment guardrails (EIP-6963)\n\nExplore the full suite: {SITE_URL}",
                "tags": ["web3", "solana", "security", "blockchain"]
            }
        }
        d_res = requests.post(dev_url, headers={"api-key": devto_key, "Content-Type": "application/json"}, json=article).json()
        if "url" in d_res:
            report_lines.append(f"Dev.to Article: {d_res['url']}")
    except Exception as e:
        report_lines.append(f"Dev.to Error: {str(e)[:80]}")

summary = "ZeroCentPlus 24/7 Global Auto-Post Report:\n\n" + ("\n".join(report_lines) if report_lines else "Waiting for API secrets.") + f"\n\nPost Content:\n{caption}"
print(summary)

# 6A. ანგარიშის გაგზავნა Gmail-ზე და Proton Mail-ზე SMTP-ით
gmail_user = os.getenv("GMAIL_USER")
gmail_pass = os.getenv("GMAIL_APP_PASSWORD")
if gmail_user and gmail_pass and report_lines:
    msg = EmailMessage()
    msg.set_content(summary)
    msg["Subject"] = "ZeroCentPlus — New Global Post Published"
    msg["From"] = gmail_user
    msg["To"] = f"{gmail_user}, {PROTON_EMAIL}"
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(gmail_user, gmail_pass)
        smtp.send_message(msg)

# 6B. სარეზერვო გაგზავნა Brevo API-ით Proton Mail-ზე
brevo_key = os.getenv("BREVO_API_KEY")
if brevo_key and report_lines:
    b_url = "https:" + s + s + "brevo.com" + s + "v3" + s + "smtp" + s + "email"
    payload = {
        "sender": {"name": "ZeroCentPlus Bot", "email": PROTON_EMAIL},
        "to": [{"email": PROTON_EMAIL}],
        "subject": "ZeroCentPlus — New Global Post Published",
        "textContent": summary
    }
    requests.post(b_url, headers={"api-key": brevo_key, "Content-Type": "application/json"}, json=payload)


