import time
import random
import json
from collections import deque
from typing import Set, Deque, Dict, Any, List

from .browser import BrowserManager
from .processor import ContentProcessor
from .models import init_db, Page

class Harvester:
    """
    Orchestrates the crawling and processing of Confluence pages.
    """

    def __init__(self, start_url: str, max_depth: int = 3, debug_port: int = 9222):
        self.start_url = start_url
        self.max_depth = max_depth

        # Components
        self.browser = BrowserManager(debug_port=debug_port)
        self.processor = ContentProcessor()
        self.db_session = init_db()

        # State
        self.visited: Set[str] = set()
        self.queue: Deque[tuple[str, int, str | None]] = deque() # (url, depth, parent_url)

    def run(self):
        """
        Starts the harvesting process.
        """
        print(f"Starting harvest at {self.start_url} with max depth {self.max_depth}")
        self.queue.append((self.start_url, 0, None))

        try:
            while self.queue:
                current_url, depth, parent_url = self.queue.popleft() # BFS

                if current_url in self.visited:
                    continue

                if depth > self.max_depth:
                    continue

                self._process_page(current_url, depth, parent_url)

        except KeyboardInterrupt:
            print("\nHarvesting interrupted by user.")
        finally:
            self.browser.close()
            self.generate_report()

    def _process_page(self, url: str, depth: int, parent_url: str | None):
        """
        Visits, scrapes, processes, and saves a single page.
        """
        print(f"Processing ({depth}/{self.max_depth}): {url}")
        self.visited.add(url)

        try:
            # 1. Navigate
            self.browser.navigate(url)

            # 2. Scrape Content
            content = self.browser.extract_content()
            if not content:
                print(f"  - No content found for {url}")
                return

            # 3. Process with LLM
            analysis = self.processor.process_page(content)
            if not analysis:
                print(f"  - Failed to analyze {url}")
                return

            print(f"  - Analyzed: {analysis.title} (Topic: {analysis.topic})")

            # 4. Persist
            existing_page = self.db_session.query(Page).filter_by(url=url).first()
            if existing_page:
                existing_page.title = analysis.title
                existing_page.summary = analysis.summary
                existing_page.topic = analysis.topic
                existing_page.relevance_score = analysis.relevance_score
                # Optional: Update parent_url or keep original discovery path
            else:
                new_page = Page(
                    url=url,
                    title=analysis.title,
                    summary=analysis.summary,
                    topic=analysis.topic,
                    relevance_score=analysis.relevance_score,
                    parent_url=parent_url
                )
                self.db_session.add(new_page)

            self.db_session.commit()

            # 5. Discover Links (if not at max depth)
            if depth < self.max_depth:
                links = self.browser.extract_links(url)
                print(f"  - Found {len(links)} links.")
                for link in links:
                    if link not in self.visited:
                        self.queue.append((link, depth + 1, url))

            # Rate Limiting
            sleep_time = random.uniform(1.0, 3.0)
            time.sleep(sleep_time)

        except Exception as e:
            print(f"Error processing {url}: {e}")
            self.db_session.rollback()

    def generate_report(self):
        """
        Generates the final JSON report from the database.
        """
        print("\nGenerating Final Report...")
        pages = self.db_session.query(Page).all()

        # Group by topic (simple clustering based on LLM output)
        # In a real scenario, we might want to normalize topics or use vector similarity.
        # For this exercise, we'll just list them.

        report_data = {
            "total_pages": len(pages),
            "knowledge_graph": [p.to_dict() for p in pages]
        }

        with open("confluence_report.json", "w", encoding="utf-8") as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)

        print(f"Report saved to confluence_report.json")

if __name__ == "__main__":
    # This block is just for testing imports/basic structure if run directly
    pass
