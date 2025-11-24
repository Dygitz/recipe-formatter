import os
from typing import List, Optional
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field

class Recipe(BaseModel):
    title: str = Field(description="The title of the recipe", default="Recipe")
    ingredients: List[str] = Field(description="List of ingredients with quantities")
    instructions: List[str] = Field(description="List of step-by-step cooking instructions")
    total_time: Optional[str] = Field(description="Total time required for the recipe (e.g. '45 mins'), if available", default=None)
    servings: Optional[str] = Field(description="Number of servings (e.g. '4 people'), if available", default=None)
    language: str = Field(description="The language of the recipe text. Must be either 'en' for English or 'de' for German.", default="en")

def process_recipe_text(text):
    """
    Uses Grok to parse raw text into a structured Recipe object.
    """ 
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY environment variable not set")

    llm = ChatGroq(temperature=0, groq_api_key=api_key, model_name="llama-3.1-8b-instant")
    
    parser = PydanticOutputParser(pydantic_object=Recipe)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful assistant that extracts recipe information from text. \n"
                   "Extract the ingredients and instructions from the provided text. \n"
                   "Format the output strictly as JSON matching the following schema: \n"
                   "{format_instructions}\n"
                   "If the text contains multiple recipes, only extract the main one. "
                   "Clean up the text to be concise and clear."),
        ("human", "{text}")
    ])
    
    chain = prompt | llm | parser
    
    try:
        result = chain.invoke({"text": text, "format_instructions": parser.get_format_instructions()})
        return result
    except Exception as e:
        raise Exception(f"Error processing text with LLM: {str(e)}")
