from selenium import webdriver
from selenium.webdriver.chrome.options import Options   
from selenium.webdriver.common.by import By
import re, time

class LinkExtractor:
    def __init__(self):
        opts = Options()
        opts.add_argument("--headless=new")
        opts.add_argument("--disable-gpu")
        opts.add_argument("--log-level=3")

        self.driver = webdriver.Chrome(options=opts)

    def extract(self, url: str) -> str | None:
        self.driver.get(url)
        time.sleep(2)

        html = self.driver.page_source

        match = re.search(
            r'window\.open\(["\']([^"\']+fuckingfast\.co/dl[^"\']+)["\']',
            html
        )

        return match.group(1) if match else None
    

    def close(self):
        self.driver.quit()