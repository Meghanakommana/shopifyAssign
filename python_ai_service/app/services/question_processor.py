import logging
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class QuestionProcessor:
    """Process query results and generate business-friendly responses"""
    
    def __init__(self):
        self.confidence_threshold = 0.5
    
    async def generate_response(self, question: str, intent: Dict[str, Any], 
                              query_result: Dict[str, Any], shopifyql_query: str) -> Dict[str, Any]:
        """
        Generate a comprehensive response with business insights
        """
        start_time = datetime.now()
        
        try:
            # Analyze the query result
            analysis = self._analyze_query_result(query_result, intent)
            
            # Generate business insights
            insights = self._generate_insights(question, intent, analysis)
            
            # Calculate confidence
            confidence = self._calculate_confidence(intent, analysis)
            
            # Generate final response
            answer = self._format_business_response(question, intent, analysis, insights)
            
            # Calculate processing time
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            return {
                'answer': answer,
                'confidence': confidence,
                'shopifyql_query': shopifyql_query,
                'data_insights': insights,
                'processing_time_ms': processing_time,
                'timestamp': datetime.utcnow()
            }
            
        except Exception as e:
            logger.error(f"Response generation failed: {e}")
            return self._fallback_response(question)
    
    def _analyze_query_result(self, query_result: Dict[str, Any], intent: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze the raw query result and extract insights"""
        if not query_result.get('success'):
            return {
                'error': query_result.get('error_message', 'Unknown error'),
                'data': [],
                'summary': 'Query failed'
            }
        
        data = query_result.get('data', [])
        category = intent.get('category', 'unknown')
        
        analysis = {
            'data': data,
            'row_count': len(data),
            'summary': '',
            'key_metrics': {},
            'trends': {},
            'recommendations': []
        }
        
        if category == 'sales':
            analysis.update(self._analyze_sales_data(data, intent))
        elif category == 'inventory':
            analysis.update(self._analyze_inventory_data(data, intent))
        elif category == 'customers':
            analysis.update(self._analyze_customer_data(data, intent))
        
        return analysis
    
    def _analyze_sales_data(self, data: list, intent: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze sales data and extract insights"""
        if not data:
            return {'summary': 'No sales data found for the specified period.'}
        
        # Calculate basic metrics
        total_sales = 0
        order_count = len(data)
        
        for row in data:
            if 'total_price' in row:
                try:
                    total_sales += float(str(row['total_price']).replace('$', '').replace(',', ''))
                except (ValueError, TypeError):
                    continue
        
        avg_order_value = total_sales / order_count if order_count > 0 else 0
        
        # Generate insights
        insights = {
            'total_sales': total_sales,
            'order_count': order_count,
            'average_order_value': avg_order_value,
            'summary': f"You made ${total_sales:,.2f} from {order_count} orders with an average order value of ${avg_order_value:.2f}.",
            'recommendations': []
        }
        
        # Add recommendations based on data
        if avg_order_value < 50:
            insights['recommendations'].append("Consider strategies to increase average order value through upselling or bundling.")
        
        if order_count < 10:
            insights['recommendations'].append("Focus on increasing order frequency through marketing campaigns.")
        
        return insights
    
    def _analyze_inventory_data(self, data: list, intent: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze inventory data and extract insights"""
        if not data:
            return {'summary': 'No inventory data found.'}
        
        # Calculate inventory metrics
        low_stock_items = []
        out_of_stock_items = []
        total_products = len(data)
        
        for row in data:
            product_title = row.get('product_title', 'Unknown Product')
            inventory_qty = row.get('inventory_quantity', 0)
            
            if inventory_qty == 0:
                out_of_stock_items.append(product_title)
            elif inventory_qty < 10:
                low_stock_items.append((product_title, inventory_qty))
        
        insights = {
            'total_products': total_products,
            'out_of_stock_count': len(out_of_stock_items),
            'low_stock_count': len(low_stock_items),
            'out_of_stock_items': out_of_stock_items[:5],  # Top 5
            'low_stock_items': low_stock_items[:5],  # Top 5
            'summary': f"You have {total_products} products, {len(out_of_stock_items)} are out of stock, and {len(low_stock_items)} are running low.",
            'recommendations': []
        }
        
        # Generate recommendations
        if out_of_stock_items:
            insights['recommendations'].append(f"Urgent: Restock {len(out_of_stock_items)} products that are completely out of stock.")
        
        if low_stock_items:
            insights['recommendations'].append(f"Consider reordering {len(low_stock_items)} products with low inventory levels.")
        
        return insights
    
    def _analyze_customer_data(self, data: list, intent: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze customer data and extract insights"""
        if not data:
            return {'summary': 'No customer data found for the specified period.'}
        
        # Calculate customer metrics
        total_customers = len(data)
        repeat_customers = 0
        total_orders = 0
        
        for row in data:
            order_count = row.get('order_count', 1)
            total_orders += order_count
            if order_count > 1:
                repeat_customers += 1
        
        repeat_customer_rate = (repeat_customers / total_customers * 100) if total_customers > 0 else 0
        avg_orders_per_customer = total_orders / total_customers if total_customers > 0 else 0
        
        insights = {
            'total_customers': total_customers,
            'repeat_customers': repeat_customers,
            'repeat_customer_rate': repeat_customer_rate,
            'total_orders': total_orders,
            'avg_orders_per_customer': avg_orders_per_customer,
            'summary': f"You have {total_customers} customers, {repeat_customers} of whom are repeat customers ({repeat_customer_rate:.1f}%).",
            'recommendations': []
        }
        
        # Generate recommendations
        if repeat_customer_rate < 20:
            insights['recommendations'].append("Focus on customer retention strategies to increase repeat purchases.")
        
        if avg_orders_per_customer < 2:
            insights['recommendations'].append("Encourage repeat purchases through follow-up marketing and loyalty programs.")
        
        return insights
    
    def _generate_insights(self, question: str, intent: Dict[str, Any], analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate additional insights and context"""
        insights = {
            'question_understanding': intent.get('category', 'unknown'),
            'data_quality': self._assess_data_quality(analysis),
            'business_impact': self._assess_business_impact(question, analysis),
            'follow_up_suggestions': self._generate_follow_up_suggestions(question, intent, analysis)
        }
        
        return insights
    
    def _assess_data_quality(self, analysis: Dict[str, Any]) -> str:
        """Assess the quality of the data returned"""
        row_count = analysis.get('row_count', 0)
        
        if row_count == 0:
            return 'poor'
        elif row_count < 5:
            return 'limited'
        elif row_count < 20:
            return 'adequate'
        else:
            return 'good'
    
    def _assess_business_impact(self, question: str, analysis: Dict[str, Any]) -> str:
        """Assess the potential business impact of the insights"""
        category = question.lower()
        
        if any(word in category for word in ['urgent', 'critical', 'emergency']):
            return 'high'
        elif any(word in category for word in ['restock', 'reorder', 'low stock']):
            return 'high'
        elif any(word in category for word in ['trend', 'forecast', 'projection']):
            return 'medium'
        else:
            return 'low'
    
    def _generate_follow_up_suggestions(self, question: str, intent: Dict[str, Any], analysis: Dict[str, Any]) -> list[str]:
        """Generate suggestions for follow-up questions"""
        category = intent.get('category', 'unknown')
        suggestions = []
        
        if category == 'sales':
            suggestions = [
                "What were my top-selling products last week?",
                "How do my sales compare to the previous period?",
                "What's my conversion rate for this period?"
            ]
        elif category == 'inventory':
            suggestions = [
                "Which products should I reorder this week?",
                "What's my inventory turnover rate?",
                "Which products have the highest demand?"
            ]
        elif category == 'customers':
            suggestions = [
                "Who are my most valuable customers?",
                "What's my customer acquisition cost?",
                "How can I improve customer retention?"
            ]
        
        return suggestions[:2]  # Limit to 2 suggestions
    
    def _calculate_confidence(self, intent: Dict[str, Any], analysis: Dict[str, Any]) -> str:
        """Calculate confidence level based on intent and data quality"""
        intent_confidence = intent.get('confidence', 0.5)
        data_quality = self._assess_data_quality(analysis)
        
        # Adjust confidence based on data quality
        if data_quality == 'poor':
            return 'low'
        elif data_quality == 'limited':
            return 'medium'
        elif intent_confidence > 0.8 and data_quality in ['adequate', 'good']:
            return 'high'
        else:
            return 'medium'
    
    def _format_business_response(self, question: str, intent: Dict[str, Any], 
                                analysis: Dict[str, Any], insights: Dict[str, Any]) -> str:
        """Format the response in business-friendly language"""
        response_parts = []
        
        # Add main summary
        if 'summary' in analysis:
            response_parts.append(analysis['summary'])
        
        # Add key metrics if available
        if 'key_metrics' in analysis:
            response_parts.append(f"Key metrics: {analysis['key_metrics']}")
        
        # Add recommendations
        if 'recommendations' in analysis and analysis['recommendations']:
            response_parts.append("Recommendations:")
            for i, rec in enumerate(analysis['recommendations'], 1):
                response_parts.append(f"{i}. {rec}")
        
        # Add context about data quality
        if insights.get('data_quality') == 'limited':
            response_parts.append("Note: Limited data available for this analysis. Consider extending the time period for more comprehensive insights.")
        
        return '\n\n'.join(response_parts)
    
    def _fallback_response(self, question: str) -> Dict[str, Any]:
        """Generate fallback response when processing fails"""
        return {
            'answer': f"I encountered an issue while analyzing your question: '{question}'. Please try rephrasing your question or contact support for assistance.",
            'confidence': 'low',
            'shopifyql_query': None,
            'data_insights': {
                'error': 'Processing failed',
                'suggestions': ['Try simplifying your question', 'Check if your Shopify store is properly connected']
            },
            'processing_time_ms': 0,
            'timestamp': datetime.utcnow()
        }
