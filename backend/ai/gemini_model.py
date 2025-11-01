import os
import google.generativeai as genai
from pathlib import Path
from dotenv import load_dotenv
import asyncio

# Load environment variables from the root directory
env_path = Path(__file__).resolve().parent.parent.parent / '.env'
load_dotenv(env_path)

# Get API key
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment variables")

# Configure the Gemini API
genai.configure(api_key=GEMINI_API_KEY)

class GeminiAgent:
    def __init__(self):
        try:
            # Create a new model instance for each agent using the latest Gemini Pro model
            self.model = genai.GenerativeModel('models/gemini-pro-latest')
            
            # List available models to help with debugging
            print("Available models:", [m.name for m in genai.list_models()])
            print("Gemini agent initialized successfully")
            
        except Exception as e:
            print(f"Error initializing Gemini API: {str(e)}")
            raise

    async def get_response(self, query: str, context: str = None, data: dict = None) -> str:
        """Get an intelligent response from the Gemini model, using both data and reasoning"""
        try:
            # Create a prompt for concise, structured responses
            system_context = """You are an expert analyst of Indian agriculture and socioeconomic data.
            Format your responses in this structure:

            1. Key Points (2-3 bullet points max)
            2. Brief Analysis (2-3 sentences)
            3. Data Sources:
               - Direct link to specific dataset on data.gov.in or other government portals
               - Reference the specific department/ministry

            Guidelines:
            - Keep responses under 100 words
            - Use bullet points for key information
            - Include only the most relevant data
            - Focus on latest/most important trends
            - Always provide direct data.gov.in or ministry portal links
            - Format source links as: [Dataset Name](URL) - Ministry/Department"""

            # Format the data context
            data_context = "Available data: " + str(data) if data else "Limited direct data available from data.gov.in"
            
            # Create the complete prompt with structure enforcement
            prompt = f"{system_context}\n\nQuestion: {query}\n\nContext: {context}\n{data_context}\n\nProvide a structured answer following the format above:"
            
            # Use executor to run sync code async
            def generate():
                try:
                    response = self.model.generate_content(prompt)
                    if response and response.text:
                        # Format the response
                        answer = response.text.strip()
                        
                        # Ensure it follows the structure
                        if not answer.startswith("Key Points:"):
                            answer = f"Key Points:\n{answer}"
                        if "Data Sources:" not in answer:
                            answer += "\nData Sources:\n- [Access the complete dataset](https://data.gov.in) - data.gov.in"
                            
                        # Validate and format any URLs in the response
                        if "data.gov.in" in answer and not "https://" in answer:
                            answer = answer.replace("data.gov.in", "https://data.gov.in")
                            
                        return answer
                    return None
                except Exception as e:
                    print(f"Generation error details: {str(e)}")
                    return None
            
            result = await asyncio.get_event_loop().run_in_executor(None, generate)
            return result if result else "I apologize, but I'm having trouble analyzing the data. Please try rephrasing your question."
            
        except Exception as e:
            print(f"Response error: {str(e)}")
            return "An error occurred while processing your request."
                
        except Exception as e:
            print(f"Error getting Gemini response: {str(e)}")
            return "I encountered an error while processing your request. Please try again or rephrase your question."
                
        except Exception as e:
            print(f"Error getting Gemini response: {e}")
            return f"I encountered an error while processing your request: {str(e)}"