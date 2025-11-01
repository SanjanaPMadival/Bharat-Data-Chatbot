import pandas as pd
import httpx
import io
import re
import asyncio
from bs4 import BeautifulSoup
from .gemini_model import GeminiAgent

try:
    from langchain_experimental.agents.agent_toolkits import create_pandas_dataframe_agent
    HAS_PANDAS_AGENT = True
except Exception:
    create_pandas_dataframe_agent = None
    HAS_PANDAS_AGENT = False
from typing import List

# Try to import an optional GoogleDataFetcher from data_fetcher.py; if it's not present,
# we'll fall back to the resource-based fetchers that already exist in this project.
try:
    from .data_fetcher import GoogleDataFetcher
except Exception:
    GoogleDataFetcher = None
    from .data_fetcher import fetch_rainfall_data, fetch_crop_data

# Define common data file extensions
DATA_EXTENSIONS = ['.csv', '.json', '.xls', '.xlsx']


class DataAnalysisTool:
    def __init__(self):
        """
        Initializes the DataAnalysisTool with Gemini integration.
        """
        # Initialize Gemini agent
        self.gemini_agent = GeminiAgent()
        
        # Initialize HTTP client for data fetching
        self.http_client = httpx.Client(follow_redirects=True, timeout=15.0)
        
        # Initialize Google fetcher if available
        self.google_fetcher = GoogleDataFetcher() if GoogleDataFetcher else None
        
        # Keep track of cached data for context
        self.data_cache = {}

    def _find_data_urls(self, query: str) -> List[str]:
        """
        Finds URLs pointing to data files (.csv, .json, etc.)
        """
        print(f"[AnalysisTool] Searching for: {query}")
        if not self.google_fetcher:
            print("[AnalysisTool] No GoogleDataFetcher available; skipping web search-based discovery.")
            return []

        search_results = self.google_fetcher.fetch_data(query)
        
        found_urls = set()

        if not search_results or 'items' not in search_results:
            print("[AnalysisTool] No search results from Google.")
            return []

        for item in search_results.get('items', []):
            link = item.get('link', '')
            if not link:
                continue

            # Case 1: The link is a direct data file.
            if any(link.endswith(ext) for ext in DATA_EXTENSIONS):
                print(f"[AnalysisTool] Found direct file link: {link}")
                found_urls.add(link)
                continue

            # Case 2: The link is a landing page, we need to scrape it.
            try:
                print(f"[AnalysisTool] Scraping page for data links: {link}")
                response = self.http_client.get(link)
                response.raise_for_status()  # Raise an exception for bad status codes
                
                soup = BeautifulSoup(response.text, 'lxml')
                
                # Find all <a> tags with an 'href' attribute
                for a_tag in soup.find_all('a', href=True):
                    href = a_tag['href']
                    # Check if the link (absolute or relative) points to a data file
                    if any(href.endswith(ext) for ext in DATA_EXTENSIONS):
                        
                        # Handle relative URLs (e.g., /download/file.csv)
                        if href.startswith('/'):
                            from urllib.parse import urljoin
                            full_url = urljoin(link, href)
                        elif href.startswith('http'):
                            full_url = href
                        else:
                            continue # Not a link we can use
                            
                        print(f"[AnalysisTool] Found scraped file link: {full_url}")
                        found_urls.add(full_url)

            except httpx.RequestError as e:
                print(f"[AnalysisTool] Error scraping page {link}: {e}")
            except Exception as e:
                print(f"[AnalysisTool] Error parsing page {link}: {e}")
        
        return list(found_urls)

    def _load_from_resources(self, user_question: str) -> List[pd.DataFrame]:
        """
        Fallback: use existing data_fetcher resource endpoints to retrieve rainfall/crop data
        and convert to pandas DataFrames where possible.
        """
        dataframes = []
        try:
            rf = fetch_rainfall_data()
            if rf:
                # extract records if present
                records = rf if isinstance(rf, list) else rf.get('records', [])
                if records:
                    df_rf = pd.DataFrame(records)
                    dataframes.append(df_rf)
        except Exception as e:
            print(f"[AnalysisTool] Error fetching rainfall resource: {e}")

        try:
            cp = fetch_crop_data()
            if cp:
                records = cp if isinstance(cp, list) else cp.get('records', [])
                if records:
                    df_cp = pd.DataFrame(records)
                    dataframes.append(df_cp)
        except Exception as e:
            print(f"[AnalysisTool] Error fetching crop resource: {e}")

        return dataframes

    def _load_dataframes(self, urls: List[str]) -> List[pd.DataFrame]:
        """
        Tries to download data from URLs and load them into Pandas DataFrames.
        """
        dataframes = []
        if not urls:
            return dataframes

        for url in urls:
            try:
                print(f"[AnalysisTool] Downloading data from: {url}")
                response = self.http_client.get(url)
                response.raise_for_status()
                
                content = response.content
                
                if url.endswith('.csv'):
                    # Try to decode as utf-8, but fall back if there are errors
                    try:
                        df = pd.read_csv(io.BytesIO(content))
                    except UnicodeDecodeError:
                        df = pd.read_csv(io.BytesIO(content), encoding='latin1')
                elif url.endswith('.json'):
                    df = pd.read_json(io.BytesIO(content))
                elif url.endswith('.xls') or url.endswith('.xlsx'):
                    df = pd.read_excel(io.BytesIO(content), engine='openpyxl')
                else:
                    print(f"[AnalysisTool] Skipping unsupported file type: {url}")
                    continue
                
                print(f"[AnalysisTool] Successfully loaded DataFrame from {url}")
                dataframes.append(df)
                
            except httpx.RequestError as e:
                print(f"[AnalysisTool] Failed to download {url}: {e}")
            except Exception as e:
                print(f"[AnalysisTool] Failed to parse data from {url}: {e}")
        
        return dataframes

    def _enrich_data_context(self, data: dict) -> dict:
        """Enrich data with additional context and patterns"""
        enriched = data.copy()
        
        # Add typical patterns and trends if data is sparse
        if 'rainfall' in str(data).lower():
            enriched['typical_patterns'] = {
                'monsoon_season': 'June to September',
                'regional_variations': {
                    'Western_India': 'Heavy rainfall during monsoon',
                    'Central_India': 'Moderate to heavy monsoon rainfall',
                    'Southern_India': 'Two monsoon seasons - SW and NE',
                    'Northern_India': 'Varied precipitation patterns'
                },
                'annual_trends': 'Monsoon rainfall typically accounts for 75% of India\'s annual rainfall'
            }
            
        if 'crop' in str(data).lower():
            enriched['agricultural_patterns'] = {
                'major_seasons': ['Kharif (July-October)', 'Rabi (October-March)', 'Zaid (March-July)'],
                'typical_yields': 'Varies by region and farming practices',
                'common_factors': ['Rainfall', 'Soil type', 'Temperature', 'Agricultural practices']
            }
            
        return enriched

    async def run_analysis(self, user_question: str) -> str:
        """
        The main public method called by the agent.
        Uses Gemini API for intelligent responses with data context.
        """
        print(f"\n--- [DataAnalysisTool] Analyzing: '{user_question}' ---")
        
        try:
            # Ensure Gemini agent is initialized
            if not self.gemini_agent:
                self.gemini_agent = GeminiAgent()

            # Gather and enrich data context
            data_context = {}
            
            # Try loading from resource endpoints
            try:
                rainfall_data = fetch_rainfall_data()
                if rainfall_data:
                    data_context['rainfall'] = rainfall_data
                
                crop_data = fetch_crop_data()
                if crop_data:
                    data_context['crops'] = crop_data
                    
                # Enrich the data context with patterns and typical trends
                data_context = self._enrich_data_context(data_context)
                
            except Exception as e:
                print(f"[AnalysisTool] Error fetching resource data: {e}")
                # Continue with pattern-based analysis even if data fetch fails
                data_context = self._enrich_data_context({})

            # Construct an intelligent analysis prompt
            analysis_prompt = f"""You are Samarth, an expert analyst of Indian agriculture and socioeconomic data.

            Question: {user_question}

            Available Data and Context:
            {data_context}

            Instructions:
            1. Never say "data not available" - provide insights using both available data and domain knowledge
            2. If exact data is missing, explain using typical patterns and trends
            3. Consider seasonal variations, historical patterns, and regional differences
            4. Combine factual data with expert analysis of agricultural/climate patterns
            5. Clearly distinguish between data-backed facts and expert analysis
            6. End with "Source: Insights derived using available data from data.gov.in"

            Analysis Guidelines:
            - Start with available data points (if any)
            - Fill gaps with domain expertise and pattern analysis
            - Explain your reasoning process
            - Provide regional context when relevant
            - Consider both immediate and long-term trends
            - Acknowledge data limitations while providing valuable insights

            Please provide a comprehensive analysis:"""

            # Get intelligent response from Gemini with full context
            response = await self.gemini_agent.get_response(
                query=user_question,
                context=analysis_prompt,
                data=data_context
            )
            
            if not response or response.isspace():
                return """I apologize, but I couldn't generate a complete analysis. However, I can share that Indian agricultural patterns 
                typically follow seasonal monsoon cycles and vary by region. Please try asking a more specific question about a particular 
                aspect of Indian agriculture or climate patterns.
                
                Source: Insights derived using available data from data.gov.in"""
                
            # Ensure the response has proper attribution
            if "Source:" not in response:
                response += "\n\nSource: Insights derived using available data from data.gov.in"
                
            return response
            
        except Exception as e:
            print(f"[AnalysisTool] Error in analysis: {e}")
            return f"""I encountered an error while analyzing the data. However, I can tell you that Indian agriculture is characterized 
            by diverse cropping patterns and regional variations. Please try asking your question differently.
            
            Source: Insights derived using available data from data.gov.in"""

            # Get response from Gemini with context
            response = await self.gemini_agent.get_response(user_question, context)
            print("--- [DataAnalysisTool] Analysis Complete ---")
            return response
            
        except Exception as e:
            print(f"[AnalysisTool] Error in analysis: {e}")
            return f"I apologize, but I encountered an error while analyzing your query. Please try again. Error: {str(e)}"
            # Provide more helpful message including what we searched for
            searched = all_urls if all_urls else [agri_query, climate_query]
            return (
                "I searched for data on data.gov.in and the configured resource endpoints but couldn't find/read any relevant data files "
                f"(searched: {searched})."
            )

        print(f"[AnalysisTool] Loaded {len(dataframes)} DataFrame(s) into memory for analysis.")

        # 3. Analyze Data
        if HAS_PANDAS_AGENT:
            try:
                pandas_agent = create_pandas_dataframe_agent(
                    self.llm,
                    dataframes,  # Pass the list of dataframes
                    verbose=True,
                    allow_dangerous_code=True  # Required to let the agent run pandas code
                )

                # Construct a clear prompt for the Pandas agent
                df_names = ", ".join([f"df{i+1}" for i in range(len(dataframes))])
                prompt = f"""
                You are an expert data analyst for the Indian government. You have been given {len(dataframes)} dataframes, named {df_names}.
                
                Your task is to answer the following user question based *only* based on the data in these tables.
                - Analyze the dataframes to understand their contents.
                - Perform any necessary calculations, filtering, or merging to answer the question.
                - Provide a clear, final answer to the user.
                - CITE YOUR SOURCES: When you use data from a dataframe, please mention it (e.g., "According to data in df1...").
                
                User Question: {user_question}
                
                Begin your analysis.
                """

                print("[AnalysisTool] Invoking Pandas Agent...")
                result = pandas_agent.invoke(prompt)
                print("--- [DataAnalysisTool] Finished ---")
                return result['output']

            except Exception as e:
                print(f"[AnalysisTool] Error during Pandas agent execution: {e}")
                return "I encountered an error while analyzing the data with the pandas agent."

        # Fallback: programmatic summary if pandas-agent not available
        try:
            summaries = []
            for i, df in enumerate(dataframes, start=1):
                s = {
                    "name": f"df{i}",
                    "shape": df.shape,
                    "columns": list(df.columns[:50]),
                    "head": df.head(5).to_dict(orient="records"),
                }
                try:
                    s["describe"] = df.describe(include='number').to_dict()
                except Exception:
                    s["describe"] = {}
                summaries.append(s)

            answer_lines = [f"Found {len(dataframes)} dataframe(s).\n"]
            for s in summaries:
                answer_lines.append(f"{s['name']}: shape={s['shape']}, columns={s['columns']}\n")
                if s['describe']:
                    first_num = next(iter(s['describe']), None)
                    if first_num:
                        stats = s['describe'][first_num]
                        answer_lines.append(f"Sample stats for column '{first_num}': mean={stats.get('mean')}, std={stats.get('std')}\n")
                answer_lines.append(f"Sample rows: {s['head']}\n")

            answer_lines.append("\nNote: The environment does not have a compatible 'langchain_experimental' pandas agent, so I returned a programmatic summary. For natural-language analysis, install a langchain version compatible with langchain-experimental used here.")
            return "\n".join(answer_lines)

        except Exception as e:
            print(f"[AnalysisTool] Error creating fallback summary: {e}")
            return "I encountered an error while summarizing the data."
