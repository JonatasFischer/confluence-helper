import re
import time
from typing import List, Set
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urljoin, urlparse

class BrowserManager:
    """
    Manages the browser connection and interaction logic.
    Connects to an existing Edge instance via Remote Debugging Port.
    """

    def __init__(self, debug_port: int = 9222):
        self.debug_port = debug_port
        self.driver: WebDriver = self._connect_to_browser()

    def _connect_to_browser(self) -> WebDriver:
        """Connects to the running Edge instance."""
        try:
            options = Options()
            options.add_experimental_option("debuggerAddress", f"127.0.0.1:{self.debug_port}")

            # Use Service object (assumes msedgedriver is in PATH)
            service = Service()

            # Ensure we don't spawn a new window but attach to existing
            driver = webdriver.Edge(service=service, options=options)
            return driver
        except Exception as e:
            raise ConnectionError(f"Could not connect to Edge on port {self.debug_port}. "
                                  f"Ensure Edge is started with --remote-debugging-port={self.debug_port}") from e

    def navigate(self, url: str):
        """Safely navigates to a URL."""
        if self.driver.current_url != url:
            self.driver.get(url)
            # Wait for body to be present to ensure page load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            time.sleep(2)  # Basic rate limiting / settling time

    def extract_content(self) -> str:
        """
        Extracts text from the main content area.
        Tries standard Confluence selectors.
        """
        # Common Confluence content selectors
        selectors = [
            "#main-content",
            ".wiki-content",
            "#content",
            "div[role='main']"
        ]

        for selector in selectors:
            try:
                element = self.driver.find_element(By.CSS_SELECTOR, selector)
                return element.text.strip()
            except:
                continue

        # Fallback: Body text (less ideal but functional)
        return self.driver.find_element(By.TAG_NAME, "body").text.strip()

    def extract_links(self, base_url: str) -> List[str]:
        """
        Extracts and filters links from the page.
        Applies Regex filtering to exclude irrelevancies.
        """
        links = []
        elements = self.driver.find_elements(By.TAG_NAME, "a")

        # Regex to exclude admin, logout, help, attachments, etc.
        exclusion_pattern = re.compile(
            r"(logout|admin|signin|login|help|attachment|download|#|javascript:|mailto:)",
            re.IGNORECASE
        )

        for el in elements:
            try:
                href = el.get_attribute("href")
                if not href:
                    continue

                # Normalize URL
                full_url = urljoin(base_url, href)

                # Check domain (stay on same domain/confluence instance)
                if urlparse(full_url).netloc != urlparse(base_url).netloc:
                    continue

                # Apply Filters
                if exclusion_pattern.search(full_url):
                    continue

                links.append(full_url)
            except:
                continue

        return list(set(links)) # Deduplicate

    def close(self):
        """Closes the connection (does not kill browser in debug mode usually)."""
        try:
            self.driver.quit()
        except:
            pass
