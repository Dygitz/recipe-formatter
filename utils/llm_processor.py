import os
from typing import List, Optional
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field

class Ingredient(BaseModel):
    quantity: str = Field(description="ONLY the numeric quantity and unit of measurement (e.g., '2', '1 cup', '1/4 teaspoon', '1 (10 oz.)', '250 g'). Do NOT include the ingredient name here. If no quantity exists, use empty string.")
    item: str = Field(description="ONLY the ingredient name and any modifiers/preparation notes (e.g., 'olive oil', 'boneless skinless chicken breasts', 'red onion, thinly sliced'). Do NOT include the quantity or unit here.")

class Recipe(BaseModel):
    title: str = Field(description="The title of the recipe", default="Recipe")
    ingredients: List[Ingredient] = Field(description="List of ingredients with separated quantity and item")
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
                   "For each ingredient, carefully separate the quantity/unit from the ingredient name:\n"
                   "- quantity: ONLY the number and unit (e.g., '2 cups', '1/4 tsp', '250 g'). Do NOT include ingredient names.\n"
                   "- item: ONLY the ingredient name and preparation notes (e.g., 'olive oil', 'chicken breasts, diced'). Do NOT include quantities or units.\n"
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
