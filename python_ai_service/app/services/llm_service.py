import os
import logging
from typing import Dict, Any, Optional
from openai import OpenAI # pyright: ignore[reportMissingImports]
try:
    from anthropic import Anthropic  # pyright: ignore[reportMissingImports]
except Exception:
    Anthropic = None

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self):
        # Initialize LLM clients
        self.openai_client = None
        self.anthropic_client = None

        # Try to initialize OpenAI
        if os.getenv('OPENAI_API_KEY'):
            self.openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

        # Try to initialize Anthropic (only if the library was imported and key present)
        if Anthropic is not None and os.getenv('ANTHROPIC_API_KEY'):
            self.anthropic_client = Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))

        # Fallback to mock if no API keys
        if not self.openai_client and not self.anthropic_client:
            logger.warning("No LLM API keys found, using mock responses")

    async def analyze_intent(self, question: str) -> Dict[str, Any]:
        """
        Analyze the intent of a natural language question
        Returns category, time period, metrics, and confidence
        """
        try:
            prompt = self._build_intent_analysis_prompt(question)
            response = await self._call_llm(prompt)
            return self._parse_intent_response(response)
        except Exception as e:
            logger.error(f"Intent analysis failed: {e}")
            return self._fallback_intent_analysis(question)

    async def generate_shopifyql(self, intent: Dict[str, Any], question: str) -> str:
        """
        Generate ShopifyQL query based on intent
        """
        try:
            prompt = self._build_shopifyql_prompt(intent, question)
            response = await self._call_llm(prompt)
            return self._clean_shopifyql_query(response)
        except Exception as e:
            logger.error(f"ShopifyQL generation failed: {e}")
            return self._fallback_shopifyql(intent)

    async def generate_response(self, question: str, intent: Dict[str, Any],
                                query_result: Dict[str, Any]) -> str:
        """
        Generate a business-friendly response based on the results
        """
        try:
            prompt = self._build_response_prompt(question, intent, query_result)
            response = await self._call_llm(prompt)
            return self._clean_response(response)
        except Exception as e:
            logger.error(f"Response generation failed: {e}")
            return self._fallback_response(query_result)

    async def _call_llm(self, prompt: str) -> str:
        """Call the appropriate LLM service"""
        if self.openai_client:
            return await self._call_openai(prompt)
        elif self.anthropic_client:
            return await self._call_anthropic(prompt)
        else:
            return self._mock_llm_response(prompt)

    async def _call_openai(self, prompt: str) -> str:
        """Call OpenAI API"""
        # Ensure OpenAI client exists before calling
        if not self.openai_client:
            raise RuntimeError("OpenAI client is not initialized")
        # Use a local reference to satisfy type checkers
        client = self.openai_client
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a Shopify analytics expert."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1000,
            temperature=0.1
        )
        # Safely extract text depending on response shape
        try:
            return response.choices[0].message.content
        except Exception:
            return str(response)

    async def _call_anthropic(self, prompt: str) -> str:
        """Call Anthropic API"""
        # Ensure anthropic client exists before calling
        if not self.anthropic_client:
            raise RuntimeError("Anthropic client is not initialized")
        response = self.anthropic_client.messages.create(
            model="claude-3-sonnet-20240229",
            max_tokens=1000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        # Depending on the Anthropic client shape, adapt as needed
        # Keep original access pattern for compatibility
        return getattr(response, "content", [response])[0].text if hasattr(response, "content") else str(response)

    def _mock_llm_response(self, prompt: str) -> str:
        """Mock LLM response for development without API keys"""
        if "intent" in prompt.lower():
            return '{"category": "sales", "time_period": "last_30_days", "metrics": ["total_sales"], "confidence": 0.8}'
        elif "shopifyql" in prompt.lower():
            return "SELECT total_sales FROM orders WHERE created_at >= '2024-01-01' GROUP BY day"
        else:
            return "Based on your data, here are the key insights from the analysis."

    def _build_intent_analysis_prompt(self, question: str) -> str:
        return f"""
        Analyze the following Shopify analytics question and extract:
        1. Category (sales, inventory, customers)
        2. Time period (if mentioned)
        3. Specific metrics or products (if mentioned)
        4. Confidence score (0-1)
        
        Question: "{question}"
        
        Respond in JSON format with keys: category, time_period, metrics, products, confidence
        """

    def _build_shopifyql_prompt(self, intent: Dict[str, Any], question: str) -> str:
        return f"""
        Generate a valid ShopifyQL query based on this analysis:
        
        Intent: {intent}
        Original Question: "{question}"
        
        Use these ShopifyQL guidelines:
        - For sales: SELECT SUM(total_price) FROM orders WHERE created_at >= 'date'
        - For inventory: SELECT product_title, inventory_quantity FROM products
        - For customers: SELECT customer_email, COUNT(*) FROM orders GROUP BY customer_email
        
        Return only the ShopifyQL query, no explanation.
        """

    def _build_response_prompt(self, question: str, intent: Dict[str, Any],
                               query_result: Dict[str, Any]) -> str:
        return f"""
        Generate a business-friendly response to this question:
        
        Question: "{question}"
        Data Category: {intent.get('category', 'unknown')}
        Query Result: {query_result}
        
        Provide a clear, actionable response in simple language. 
        Focus on business insights and recommendations.
        """

    def _parse_intent_response(self, response: str) -> Dict[str, Any]:
        """Parse LLM response into intent structure"""
        try:
            import json
            return json.loads(response)
        except:
            # Fallback parsing
            return {
                "category": "sales",
                "time_period": "last_30_days",
                "metrics": ["total_sales"],
                "confidence": 0.5
            }

    def _clean_shopifyql_query(self, query: str) -> str:
        """Clean and validate ShopifyQL query"""
        # Remove markdown formatting, extra whitespace
        cleaned = query.strip().replace('```sql', '').replace('```', '')
        return cleaned

    def _clean_response(self, response: str) -> str:
        """Clean LLM response"""
        return response.strip().replace('"', '').replace('\n\n\n', '\n\n')

    def _fallback_intent_analysis(self, question: str) -> Dict[str, Any]:
        """Fallback intent analysis using keyword matching"""
        question_lower = question.lower()

        category = "sales"
        if any(word in question_lower for word in ["inventory", "stock", "product"]):
            category = "inventory"
        elif any(word in question_lower for word in ["customer", "buyer"]):
            category = "customers"

        time_period = "last_30_days"
        if "last week" in question_lower:
            time_period = "last_7_days"
        elif "yesterday" in question_lower:
            time_period = "yesterday"
        elif "last month" in question_lower:
            time_period = "last_30_days"

        return {
            "category": category,
            "time_period": time_period,
            "metrics": ["total_sales"],
            "confidence": 0.6
        }

    def _fallback_shopifyql(self, intent: Dict[str, Any]) -> str:
        """Fallback ShopifyQL query"""
        category = intent.get('category', 'sales')
        time_period = intent.get('time_period', 'last_30_days')

        if category == 'inventory':
            return "SELECT product_title, inventory_quantity FROM products ORDER BY inventory_quantity ASC LIMIT 10"
        elif category == 'customers':
            return "SELECT customer_email, COUNT(*) as order_count FROM orders GROUP BY customer_email ORDER BY order_count DESC LIMIT 10"
        else:
            return f"SELECT total_price FROM orders WHERE created_at >= '{self._get_date_from_period(time_period)}' ORDER BY created_at DESC"

    def _fallback_response(self, query_result: Dict[str, Any]) -> str:
        """Fallback business response"""
        if query_result.get('success'):
            return "Based on your data analysis, here are the key insights. Please review the detailed results for specific metrics."
        else:
            return "I encountered an issue while analyzing your data. Please try rephrasing your question or contact support."

    def _get_date_from_period(self, period: str) -> str:
        """Convert time period to date string"""
        from datetime import datetime, timedelta

        if period == "last_7_days":
            return (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        elif period == "yesterday":
            return (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        else:  # last_30_days
            return (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
