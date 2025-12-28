# Sample API Requests & Responses

This document provides practical examples of how to interact with the AI-Powered Shopify Analytics API.

## Authentication Flow

### 1. Initiate Shopify OAuth
```bash
curl -X GET "http://localhost:3000/api/v1/auth/shopify?shop=your-store.myshopify.com" \
  -L
```

**Response**: Redirects to Shopify OAuth page for user authorization

### 2. OAuth Callback (After User Authorization)
```bash
# This is handled automatically by the app, but here's what happens:
GET /api/v1/auth/shopify/callback?code=abc123&shop=your-store.myshopify.com&state=xyz789

# Returns:
{
  "success": true,
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "shop_domain": "your-store.myshopify.com",
    "connected_at": "2024-01-01T00:00:00Z"
  }
}
```

## Question Processing Examples

### Example 1: Sales Analysis
**Request**:
```bash
curl -X POST "http://localhost:3000/api/v1/questions" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "your-store.myshopify.com",
    "question": "What were my top 5 selling products last week?"
  }'
```

**Response** (Status 202 Accepted):
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "pending",
  "message": "Question is being processed"
}
```

**Get Result**:
```bash
curl -X GET "http://localhost:3000/api/v1/questions/123e4567-e89b-12d3-a456-426614174000" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Response** (Status 200):
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "question": "What were my top 5 selling products last week?",
  "status": "completed",
  "answer": "Your top 5 selling products from January 8-14:\n\n1. Blue T-Shirt - 25 units\n2. Red Hoodie - 18 units\n3. Black Jeans - 12 units\n4. White Sneakers - 8 units\n5. Green Hat - 6 units\n\nBased on this data, I recommend:\n1. Consider restocking Blue T-Shirts and Red Hoodies as they're your best performers\n2. Focus marketing efforts on Black Jeans and White Sneakers to boost their sales\n3. Monitor Green Hat performance - consider promotions if sales don't improve\n\nYour total sales volume was 69 units with an average of 13.8 units per product.",
  "confidence": "high",
  "shopifyql_query": "SELECT product_title, SUM(quantity) as units_sold FROM products JOIN order_lines ON products.id = order_lines.product_id JOIN orders ON order_lines.order_id = orders.id WHERE orders.created_at >= '2024-01-08' GROUP BY product_title ORDER BY units_sold DESC LIMIT 5",
  "processing_time_seconds": 2.45,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:02Z"
}
```

### Example 2: Inventory Management
**Request**:
```bash
curl -X POST "http://localhost:3000/api/v1/questions" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "your-store.myshopify.com",
    "question": "Which products are likely to go out of stock in 7 days?"
  }'
```

**Response**:
```json
{
  "id": "987fcdeb-51a2-43d1-9c4f-123456789abc",
  "question": "Which products are likely to go out of stock in 7 days?",
  "status": "completed",
  "answer": "Products at risk of stockout within 7 days:\n\n🔴 Critical (Immediate Action Required):\n- Black Jeans: 0 units (OUT OF STOCK)\n- Red Hoodie: 2 units (Critical)\n\n🟡 Warning (Monitor Closely):\n- White Sneakers: 8 units (Low stock)\n- Blue T-Shirt: 5 units (Low stock)\n\nBased on your recent sales velocity:\n- Red Hoodies sell 2.5 units/day - will be out in 1 day\n- White Sneakers sell 1.2 units/day - will be out in 7 days\n- Blue T-Shirts sell 0.8 units/day - will be out in 6 days\n\nRecommendations:\n1. Order 20 Red Hoodies immediately\n2. Restock White Sneakers (15 units recommended)\n3. Increase Blue T-Shirt inventory (10 units recommended)\n\nTotal estimated reorder value: $450",
  "confidence": "high",
  "shopifyql_query": "SELECT product_title, inventory_quantity, (SELECT AVG(quantity) FROM order_lines JOIN orders ON order_lines.order_id = orders.id WHERE order_lines.product_id = products.id AND orders.created_at >= '2024-01-08') * 7 as daily_avg FROM products WHERE inventory_quantity < (SELECT AVG(quantity) FROM order_lines JOIN orders ON order_lines.order_id = orders.id WHERE order_lines.product_id = products.id AND orders.created_at >= '2024-01-08') * 7",
  "processing_time_seconds": 3.12,
  "created_at": "2024-01-15T11:00:00Z",
  "updated_at": "2024-01-15T11:00:03Z"
}
```

### Example 3: Customer Insights
**Request**:
```bash
curl -X POST "http://localhost:3000/api/v1/questions" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "your-store.myshopify.com",
    "question": "Which customers placed repeat orders in the last 90 days?"
  }'
```

**Response**:
```json
{
  "id": "456789ab-cdef-1234-5678-90abcdef1234",
  "question": "Which customers placed repeat orders in the last 90 days?",
  "status": "completed",
  "answer": "Repeat customers analysis (last 90 days):\n\n📊 Summary:\n- Total customers: 47\n- Repeat customers: 12 (25.5%)\n- Average orders per repeat customer: 3.2\n- Repeat customer revenue: $8,450 (65% of total revenue)\n\n🏆 Top Repeat Customers:\n1. john@example.com - 5 orders, $425 spent\n2. jane@example.com - 4 orders, $380 spent\n3. bob@example.com - 3 orders, $290 spent\n\n💡 Insights:\n- Your repeat customer rate of 25.5% is healthy but has room for improvement\n- Repeat customers generate 2.5x more revenue per customer\n- Focus retention efforts on customers with 2-3 orders to increase their purchase frequency\n\n📋 Recommendations:\n1. Create a loyalty program targeting repeat customers\n2. Send personalized follow-up emails 30 days after purchase\n3. Offer exclusive discounts to customers with 3+ orders",
  "confidence": "high",
  "shopifyql_query": "SELECT customer_email, COUNT(*) as order_count FROM orders WHERE created_at >= '2023-10-17' GROUP BY customer_email HAVING COUNT(*) > 1 ORDER BY order_count DESC",
  "processing_time_seconds": 1.89,
  "created_at": "2024-01-15T12:00:00Z",
  "updated_at": "2024-01-15T12:00:02Z"
}
```

### Example 4: Forecasting
**Request**:
```bash
curl -X POST "http://localhost:3000/api/v1/questions" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "your-store.myshopify.com",
    "question": "How much inventory should I reorder based on last 30 days sales?"
  }'
```

**Response**:
```json
{
  "id": "789abcde-f012-3456-7890-1234567890ab",
  "question": "How much inventory should I reorder based on last 30 days sales?",
  "status": "completed",
  "answer": "Based on your last 30 days sales analysis:\n\n📈 Sales Trends:\n- Average daily sales: 12.5 units\n- Peak day: Saturday (18 units)\n- Slowest day: Tuesday (8 units)\n- Total 30-day sales: 375 units\n\n🎯 Reorder Recommendations:\n1. Blue T-Shirt: Reorder 30 units (selling 1.0/day, 15-day stock)\n2. Red Hoodie: Reorder 50 units (selling 1.7/day, 12-day stock)\n3. Black Jeans: Reorder 25 units (selling 0.8/day, 31-day stock)\n4. White Sneakers: Reorder 40 units (selling 1.3/day, 15-day stock)\n5. Green Hat: Reorder 20 units (selling 0.7/day, 29-day stock)\n\n💰 Investment Summary:\n- Total reorder investment: $2,150\n- Expected monthly revenue: $4,200\n- ROI projection: 195%\n\n⚡ Urgent Actions:\n- Red Hoodies are moving fast - reorder immediately\n- Blue T-Shirts and White Sneakers need attention within 3 days",
  "confidence": "medium",
  "shopifyql_query": "SELECT product_title, SUM(quantity) as total_sold, AVG(quantity) as avg_daily_sales FROM products JOIN order_lines ON products.id = order_lines.product_id JOIN orders ON order_lines.order_id = orders.id WHERE orders.created_at >= '2023-12-16' GROUP BY product_title ORDER BY avg_daily_sales DESC",
  "processing_time_seconds": 4.23,
  "created_at": "2024-01-15T13:00:00Z",
  "updated_at": "2024-01-15T13:00:04Z"
}
```

## Error Handling Examples

### Invalid Authentication
```bash
curl -X POST "http://localhost:3000/api/v1/questions" \
  -H "Authorization: Bearer invalid_token" \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "your-store.myshopify.com",
    "question": "What are my sales?"
  }'
```

**Response** (Status 401):
```json
{
  "error": "Invalid authentication token"
}
```

### Missing Required Fields
```bash
curl -X POST "http://localhost:3000/api/v1/questions" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What are my sales?"
  }'
```

**Response** (Status 400):
```json
{
  "error": "param is missing or the value is empty: store_id"
}
```

### Processing Error
**Response** (Status 500):
```json
{
  "id": "error-case-id",
  "question": "What are my sales?",
  "status": "failed",
  "answer": "I encountered an issue while analyzing your question: 'What are my sales?'. Please try rephrasing your question or contact support for assistance.",
  "confidence": "low",
  "shopifyql_query": null,
  "processing_time_seconds": 0.0,
  "created_at": "2024-01-15T14:00:00Z",
  "updated_at": "2024-01-15T14:00:00Z"
}
```

## Health Check

### API Health
```bash
curl -X GET "http://localhost:3000/api/v1/health"
```

**Response**:
```json
{
  "status": "ok",
  "timestamp": "2024-01-15T15:00:00Z",
  "version": "1.0.0"
}
```

### Python AI Service Health
```bash
curl -X GET "http://localhost:8000/health"
```

**Response**:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T15:00:00Z",
  "version": "1.0.0"
}
```

## Question History

### List Recent Questions
```bash
curl -X GET "http://localhost:3000/api/v1/questions" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Response**:
```json
[
  {
    "id": "789abcde-f012-3456-7890-1234567890ab",
    "question": "How much inventory should I reorder based on last 30 days sales?",
    "status": "completed",
    "created_at": "2024-01-15T13:00:00Z"
  },
  {
    "id": "456789ab-cdef-1234-5678-90abcdef1234",
    "question": "Which customers placed repeat orders in the last 90 days?",
    "status": "completed",
    "created_at": "2024-01-15T12:00:00Z"
  },
  {
    "id": "987fcdeb-51a2-43d1-9c4f-123456789abc",
    "question": "Which products are likely to go out of stock in 7 days?",
    "status": "completed",
    "created_at": "2024-01-15T11:00:00Z"
  }
]
```

## Testing with Different Question Types

### Sales Questions
- "How much did I make in sales yesterday?"
- "What's my daily sales trend this week?"
- "Which products sold the most this month?"
- "How do my sales compare to last month?"

### Inventory Questions
- "What products do I need to restock?"
- "Which items have the lowest inventory?"
- "How many units of each product do I have?"
- "What will be out of stock next week?"

### Customer Questions
- "How many new customers did I get this month?"
- "Which customers haven't ordered recently?"
- "What's my customer retention rate?"
- "Who are my most valuable customers?"

### Performance Questions
- "What's my average order value?"
- "How many orders do I process per day?"
- "What's my conversion rate?"
- "When are my busiest sales periods?"

## Rate Limiting

The API implements rate limiting to ensure fair usage:

- **Authenticated requests**: 100 requests per minute
- **Public requests**: 10 requests per minute

Rate limit headers are included in responses:
```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1642254000
```

## Best Practices

1. **Always use HTTPS** in production
2. **Store JWT tokens securely** (never in client-side storage)
3. **Handle async processing** - questions take 1-5 seconds to process
4. **Cache responses** when appropriate
5. **Monitor processing times** for performance optimization
6. **Use proper error handling** in your client application
7. **Implement retry logic** for transient failures
8. **Log correlation IDs** for debugging
