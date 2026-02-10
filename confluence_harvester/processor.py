import os
from typing import Optional
from langchain_aws import ChatBedrock
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import ValidationError

from .models import PageAnalysis

class ContentProcessor:
    """
    Handles interaction with the LLM (AWS Bedrock / Claude 3 Haiku) to process and classify content.
    """

    def __init__(self, model_id: str = "anthropic.claude-3-haiku-20240307-v1:0", region_name: str = "us-east-1"):
        """
        Initializes the Bedrock client.
        Credentials (AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY) and Region (AWS_DEFAULT_REGION)
        should be set in environment variables or ~/.aws/credentials.
        """

        # Initialize ChatBedrock
        # model_kwargs are specific to the model provider (Anthropic in this case)
        self.llm = ChatBedrock(
            model_id=model_id,
            region_name=region_name,
            model_kwargs={
                "temperature": 0.0,
                "max_tokens": 4096  # Claude supports larger output
            }
        )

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
        # Claude 3 Haiku has a 200k context window, but we still truncate to save costs/time.
        # Increased limit slightly as Haiku is cheaper/faster.
        truncated_text = text[:15000]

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
            # Note: Sometimes models output extra text before/after JSON.
            # PydanticOutputParser usually handles this, or we might need a JsonOutputParser.
            return self.parser.parse(response.content)

        except ValidationError as e:
            print(f"Validation Error processing page: {e}")
            return None
        except Exception as e:
            print(f"Error calling LLM: {e}")
            return None
