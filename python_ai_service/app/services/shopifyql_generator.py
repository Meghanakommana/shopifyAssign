import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class ShopifyQLGenerator:
    """Generates ShopifyQL queries based on intent analysis"""
    
    def __init__(self):
        self.templates = {
            'sales': {
                'total_sales': 'SELECT total_price FROM orders WHERE created_at >= \'{date}\'',
                'daily_sales': 'SELECT day(created_at) as date, SUM(total_price) as total_sales FROM orders WHERE created_at >= \'{date}\' GROUP BY day(created_at)',
                'product_sales': 'SELECT product_title, SUM(quantity) as units_sold, SUM(total_price) as revenue FROM products JOIN order_lines ON products.id = order_lines.product_id JOIN orders ON order_lines.order_id = orders.id WHERE orders.created_at >= \'{date}\' GROUP BY product_title ORDER BY revenue DESC',
                'top_products': 'SELECT product_title, SUM(quantity) as units_sold FROM products JOIN order_lines ON products.id = order_lines.product_id JOIN orders ON order_lines.order_id = orders.id WHERE orders.created_at >= \'{date}\' GROUP BY product_title ORDER BY units_sold DESC LIMIT {limit}'
            },
            'inventory': {
                'current_stock': 'SELECT product_title, inventory_quantity FROM products ORDER BY inventory_quantity ASC',
                'low_stock': 'SELECT product_title, inventory_quantity FROM products WHERE inventory_quantity < {threshold} ORDER BY inventory_quantity ASC',
                'stock_projection': 'SELECT product_title, inventory_quantity, (SELECT SUM(quantity) FROM order_lines JOIN orders ON order_lines.order_id = orders.id WHERE order_lines.product_id = products.id AND orders.created_at >= \'{date}\') as recent_sales FROM products',
                'reorder_recommendations': 'SELECT product_title, inventory_quantity, (SELECT AVG(quantity) FROM order_lines JOIN orders ON order_lines.order_id = orders.id WHERE order_lines.product_id = products.id AND orders.created_at >= \'{date}\') * 7 as daily_avg FROM products WHERE inventory_quantity < (SELECT AVG(quantity) FROM order_lines JOIN orders ON order_lines.order_id = orders.id WHERE order_lines.product_id = products.id AND orders.created_at >= \'{date}\') * 7'
            },
            'customers': {
                'total_customers': 'SELECT COUNT(DISTINCT customer_email) FROM orders WHERE created_at >= \'{date}\'',
                'repeat_customers': 'SELECT customer_email, COUNT(*) as order_count FROM orders WHERE created_at >= \'{date}\' GROUP BY customer_email HAVING COUNT(*) > 1 ORDER BY order_count DESC',
                'customer_segmentation': 'SELECT customer_email, SUM(total_price) as total_spent, COUNT(*) as order_count FROM orders WHERE created_at >= \'{date}\' GROUP BY customer_email ORDER BY total_spent DESC',
                'new_customers': 'SELECT customer_email, created_at as first_order_date FROM orders WHERE created_at >= \'{date}\' AND customer_email NOT IN (SELECT customer_email FROM orders WHERE created_at < \'{date}\')'
            }
        }
    
    async def generate_query(self, question: str, intent: Dict[str, Any], store_id: str) -> str:
        """
        Generate ShopifyQL query based on intent and question
        """
        # Ensure defaults so variables are available in the exception path
        category = 'sales'
        time_period = 'last_30_days'
        try:
            category = intent.get('category', category)
            time_period = intent.get('time_period', time_period)
            metrics = intent.get('metrics', ['total_sales'])
            
            # Get date range based on time period
            date_from = self._get_date_from_period(time_period)
            
            # Select appropriate template based on category and metrics
            query = self._select_template(category, metrics, date_from, intent, question)
            
            # Add any product-specific filters
            if intent.get('products'):
                query = self._add_product_filter(query, intent['products'])
            
            logger.info(f"Generated ShopifyQL: {query[:200]}...")
            return query
            
        except Exception as e:
            logger.error(f"ShopifyQL generation failed: {e}")
            return self._fallback_query(category, time_period)
    
    def _select_template(self, category: str, metrics: list[str], date_from: str, 
                        intent: Dict[str, Any], question: str) -> str:
        """Select the most appropriate query template"""
        
        question_lower = question.lower()
        
        # Sales-related queries
        if category == 'sales':
            if any(word in question_lower for word in ['top', 'best', 'highest']):
                return self.templates['sales']['top_products'].format(
                    date=date_from, 
                    limit=self._extract_limit(intent, 5)
                )
            elif any(word in question_lower for word in ['daily', 'trend', 'over time']):
                return self.templates['sales']['daily_sales'].format(date=date_from)
            elif any(word in question_lower for word in ['product', 'item']):
                return self.templates['sales']['product_sales'].format(date=date_from)
            else:
                return self.templates['sales']['total_sales'].format(date=date_from)
        
        # Inventory-related queries
        elif category == 'inventory':
            if any(word in question_lower for word in ['low', 'running out', 'stock out']):
                threshold = self._extract_threshold(intent, 10)
                return self.templates['inventory']['low_stock'].format(threshold=threshold)
            elif any(word in question_lower for word in ['reorder', 'need', 'projection']):
                return self.templates['inventory']['reorder_recommendations'].format(date=date_from)
            elif any(word in question_lower for word in ['projection', 'forecast']):
                return self.templates['inventory']['stock_projection'].format(date=date_from)
            else:
                return self.templates['inventory']['current_stock']
        
        # Customer-related queries
        elif category == 'customers':
            if any(word in question_lower for word in ['repeat', 'loyal', 'returning']):
                return self.templates['customers']['repeat_customers']
            elif any(word in question_lower for word in ['new', 'acquisition']):
                return self.templates['customers']['new_customers'].format(date=date_from)
            elif any(word in question_lower for word in ['segment', 'value']):
                return self.templates['customers']['customer_segmentation'].format(date=date_from)
            else:
                return self.templates['customers']['total_customers'].format(date=date_from)
        
        # Default fallback
        return self._fallback_query(category, 'last_30_days')
    
    def _add_product_filter(self, query: str, products: list[str]) -> str:
        """Add product-specific filter to query"""
        if not products:
            return query
        
        # Simple product filter - in production, this would be more sophisticated
        product_names = "', '".join(products[:5])  # Limit to first 5 products
        filter_clause = f" AND product_title IN ('{product_names}')"
        
        if 'WHERE' in query:
            return query.replace('WHERE', f'WHERE{filter_clause}')
        else:
            return query.replace('GROUP BY', f'WHERE product_title IN (\'{product_names}\') GROUP BY')
    
    def _extract_limit(self, intent: Dict[str, Any], default: int = 10) -> int:
        """Extract limit from question or use default"""
        # In a real implementation, this would parse numbers from the question
        return default
    
    def _extract_threshold(self, intent: Dict[str, Any], default: int = 10) -> int:
        """Extract threshold from question or use default"""
        # In a real implementation, this would parse numbers from the question
        return default
    
    def _get_date_from_period(self, period: str) -> str:
        """Convert time period to date string"""
        if period == "last_7_days":
            return (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        elif period == "yesterday":
            return (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        elif period == "last_month":
            return (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        else:  # last_30_days
            return (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    
    def _fallback_query(self, category: str, time_period: str) -> str:
        """Generate fallback query when template selection fails"""
        date_from = self._get_date_from_period(time_period)
        
        if category == 'inventory':
            return "SELECT product_title, inventory_quantity FROM products ORDER BY inventory_quantity ASC LIMIT 10"
        elif category == 'customers':
            return f"SELECT customer_email, COUNT(*) as order_count FROM orders WHERE created_at >= '{date_from}' GROUP BY customer_email ORDER BY order_count DESC LIMIT 10"
        else:  # sales
            return f"SELECT total_price FROM orders WHERE created_at >= '{date_from}' ORDER BY created_at DESC"
    
    def validate_query(self, query: str) -> Dict[str, Any]:
        """
        Basic ShopifyQL query validation
        """
        validation_result = {
            'valid': True,
            'errors': [],
            'warnings': []
        }
        
        # Basic syntax checks
        required_keywords = ['SELECT', 'FROM']
        for keyword in required_keywords:
            if keyword.upper() not in query.upper():
                validation_result['errors'].append(f"Missing required keyword: {keyword}")
                validation_result['valid'] = False
        
        # Check for common Shopify tables
        valid_tables = ['orders', 'products', 'customers', 'order_lines']
        table_found = any(table in query.upper() for table in valid_tables)
        if not table_found:
            validation_result['errors'].append("No valid Shopify table found in query")
            validation_result['valid'] = False
        
        # Length checks
        if len(query) > 1000:
            validation_result['warnings'].append("Query is quite long, consider simplifying")
        
        return validation_result
