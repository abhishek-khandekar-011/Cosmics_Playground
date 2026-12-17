import os
from pathlib import Path
import re
import smtplib
from bs4 import BeautifulSoup
from dotenv import load_dotenv
import requests

env_path = Path(r"C:\Users\Shubhangi\PycharmProjects\PythonProject22\.venv\Scripts\.env")
load_dotenv(dotenv_path=env_path)

url = "https://amzn.in/d/06DhoLae"

header = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_5) AppleWebKit/537.36"
        " (KHTML, like Gecko) Chrome/84.0.4147.125 Safari/537.36"
    ),
    "Accept-Language": "en-GB,en-US;q=0.9,en;q=0.8",
}

response = requests.get(url, headers=header)
soup = BeautifulSoup(response.content, "html.parser")

# <-- Updated line here:
price_element = soup.find(class_="a-price-whole")
title_element = soup.find(id="productTitle")

if price_element and title_element:
    price = price_element.get_text().strip()
    title = title_element.get_text().strip()
    print("Raw price text:", repr(price))

    # Strip currency symbols, commas, and trailing dots
    cleaned_price = re.sub(r"[^\d.]", "", price).rstrip(".")

    if cleaned_price:
        price_as_float = float(cleaned_price)
    else:
        print("Could not extract a number from the price element.")
        raise SystemExit

    print(f"Product: {title}")
    print(f"Price: ₹{price_as_float}")

    BUY_PRICE = 1000  # Change this to your target price in INR

    if price_as_float < BUY_PRICE:
        message = f"{title} is on sale for ₹{price_as_float}!"

        with smtplib.SMTP(os.environ["SMTP_ADDRESS"], port=587) as connection:
            connection.starttls()
            connection.login(os.environ["EMAIL_ADDRESS"], os.environ["EMAIL_PASSWORD"])
            connection.sendmail(
                from_addr=os.environ["EMAIL_ADDRESS"],
                to_addrs=os.environ["EMAIL_ADDRESS"],
                msg=f"Subject:Amazon Price Alert!\n\n{message}\n{url}".encode("utf-8"),
            )
        print("Email alert sent!")
    else:
        print("Price is still above target. No email sent.")
else:
    print(
        "Could not find price or title. Amazon may have served a CAPTCHA or"
        " blocked the request."
    )