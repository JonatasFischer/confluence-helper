import os
from typing import Optional
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import ValidationError

from .models import PageAnalysis

class ContentProcessor:
    """
    Handles interaction with the LLM to process and classify content.
    """

    def __init__(self, model_name: str = "gpt-3.5-turbo"):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            # For the purpose of this exercise, we assume the user will provide it.
            # In a real scenario, we might raise an error or warn.
            pass

        self.llm = ChatOpenAI(model=model_name, temperature=0, openai_api_key=api_key)
        self.parser = PydanticOutputParser(pydantic_object=PageAnalysis)

        self.prompt = ChatPromptTemplate.from_template(
            """
            You are a Knowledge Harvester. Analyze the following Confluence page content.

            Content:
            {content}

            Extract the following information:
            1. Title: A clean title.
            2. Summary: A concise summary of the key information.
            3. Topic: The main technical topic or category.
            4. Relevance Score: A score from 1-10 based on how useful this is for a technical knowledge base (1=irrelevant/meta, 10=highly technical/documentation).

            {format_instructions}
            """
        )

    def process_page(self, text: str) -> Optional[PageAnalysis]:
        """
        Processes the raw text using LLM to generate structured data.
        """
        # Truncate content to avoid token limits and reduce cost
        # Approx 4 chars per token. 8000 chars is roughly 2000 tokens.
        truncated_text = text[:8000]

        if not truncated_text.strip():
            return None

        try:
            # Generate the prompt with format instructions
            _input = self.prompt.format_messages(
                content=truncated_text,
                format_instructions=self.parser.get_format_instructions()
            )

            # Call LLM
            response = self.llm.invoke(_input)

            # Parse Output
            return self.parser.parse(response.content)

        except ValidationError as e:
            print(f"Validation Error processing page: {e}")
            return None
        except Exception as e:
            print(f"Error calling LLM: {e}")
            return None
