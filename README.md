# AI-Powered Shopify Analytics Application

A comprehensive analytics application that connects to Shopify stores, processes natural language questions, generates ShopifyQL queries, and returns business-friendly insights.

## Architecture Overview

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Rails API     │────│  Python AI      │────│   Shopify API   │
│   (Gateway)     │    │  Service        │    │   (Data Source) │
└─────────────────┘    └─────────────────┘    └─────────────────┘
     │                        │                        │
     │                        │                        │
     ▼                        ▼                        ▼
OAuth Auth            LLM Processing            ShopifyQL Queries
Request Validation    ShopifyQL Generation      Data Retrieval
Response Formatting   Intent Classification     Post-processing
```

## Features

### Core Capabilities
- **Natural Language Processing**: Convert business questions into actionable insights
- **ShopifyQL Generation**: Automatic generation of Shopify queries
- **Business Intelligence**: Transform raw data into business-friendly language
- **OAuth Authentication**: Secure Shopify store connection
- **Real-time Processing**: Async job processing with status tracking

### Supported Question Types
- **Sales Analysis**: "What were my top 5 selling products last week?"
- **Inventory Management**: "Which products are likely to go out of stock in 7 days?"
- **Customer Insights**: "Which customers placed repeat orders in the last 90 days?"
- **Forecasting**: "How much inventory should I reorder based on last 30 days sales?"

## Technology Stack

### Backend (Rails API)
- **Framework**: Ruby on Rails 7 (API-only)
- **Database**: PostgreSQL
- **Authentication**: Shopify OAuth 2.0
- **Background Jobs**: Sidekiq
- **API Documentation**: JSON:API format

### AI Service (Python)
- **Framework**: FastAPI
- **LLM Integration**: OpenAI GPT-4 / Anthropic Claude (configurable)
- **Data Processing**: Pandas/NumPy
- **API Communication**: HTTPX
- **Async Processing**: Asyncio

### Infrastructure
- **Database**: PostgreSQL
- **Cache**: Redis
- **Job Queue**: Sidekiq
- **Deployment**: Docker-ready

## Quick Start

### Prerequisites
- Ruby 3.1+
- Python 3.9+
- PostgreSQL 13+
- Redis 6+
- Shopify Partner Account

### 1. Clone Repository
```bash
git clone <repository-url>
cd shopify_analytics
```

### 2. Setup Rails API
```bash
cd rails_api
bundle install
cp .env.example .env
# Edit .env with your configuration
rails db:create db:migrate
rails server -p 3000
```

### 3. Setup Python AI Service
```bash
cd python_ai_service
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
export OPENAI_API_KEY=your_openai_key  # or ANTHROPIC_API_KEY
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Configure Shopify App
1. Create a Shopify Partner account
2. Create a new app
3. Set redirect URLs:
   - `http://localhost:3000/api/v1/auth/shopify/callback`
4. Configure OAuth scopes:
   - `read_products`
   - `read_orders`
   - `read_customers`
   - `read_inventory`

### 5. Test the Application
```bash
# Health check
curl http://localhost:3000/api/v1/health

# Process a question
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "your-store.myshopify.com",
    "question": "What were my top selling products last week?"
  }'
```

## API Documentation

### Authentication Endpoints

#### POST /api/v1/auth/shopify
Initiates Shopify OAuth flow
```
GET /api/v1/auth/shopify?shop=your-store.myshopify.com
```

#### GET /api/v1/auth/shopify/callback
Handles OAuth callback and returns JWT token

### Question Processing Endpoints

#### POST /api/v1/questions
Submit a natural language question
```json
{
  "store_id": "your-store.myshopify.com",
  "question": "How many units of Product X will I need next month?"
}
```

#### GET /api/v1/questions/:id
Get processing status and results
```json
{
  "id": "uuid",
  "question": "How many units of Product X will I need next month?",
  "status": "completed",
  "answer": "Based on recent sales trends...",
  "confidence": "high",
  "shopifyql_query": "SELECT product_title, SUM(quantity) FROM...",
  "processing_time_seconds": 2.5,
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### GET /api/v1/questions
List recent questions

### Response Format
All responses follow JSON:API format:
```json
{
  "data": {
    "type": "question",
    "id": "uuid",
    "attributes": {
      "question": "string",
      "status": "pending|processing|completed|failed",
      "answer": "string",
      "confidence": "low|medium|high",
      "shopifyql_query": "string",
      "processing_time_seconds": "number"
    }
  }
}
```

## Agent Workflow

The AI agent follows this workflow for each question:

1. **Intent Classification**
   - Identify question category (sales/inventory/customers)
   - Extract time periods and metrics
   - Determine confidence level

2. **ShopifyQL Generation**
   - Select appropriate query templates
   - Apply time-based filters
   - Add product/customer specific conditions
   - Validate query syntax

3. **Data Execution**
   - Execute ShopifyQL query via Shopify API
   - Handle rate limiting and errors
   - Process and format results

4. **Business Intelligence**
   - Calculate key metrics and KPIs
   - Identify trends and patterns
   - Generate actionable recommendations
   - Assess data quality and confidence

5. **Response Generation**
   - Convert technical results to business language
   - Include contextual insights
   - Provide follow-up suggestions
   - Format for readability

## Environment Configuration

### Rails API (.env)
```bash
# Shopify Configuration
SHOPIFY_API_KEY=your_shopify_api_key
SHOPIFY_API_SECRET=your_shopify_api_secret
SHOPIFY_SCOPES=read_products,read_orders,read_customers,read_inventory
SHOPIFY_APP_URL=http://localhost:3000

# Database
DATABASE_USERNAME=postgres
DATABASE_PASSWORD=your_password
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_NAME=shopify_analytics

# Python AI Service
PYTHON_AI_SERVICE_URL=http://localhost:8000
PYTHON_AI_SERVICE_TIMEOUT=30

# Security
JWT_SECRET=your_super_secret_jwt_key_here

# Redis
REDIS_URL=redis://localhost:6379/0
```

### Python AI Service (.env)
```bash
# LLM Configuration
OPENAI_API_KEY=your_openai_key  # or ANTHROPIC_API_KEY
LLM_MODEL=gpt-4  # or claude-3-sonnet-20240229

# Shopify Configuration
SHOPIFY_API_VERSION=2024-01

# Logging
LOG_LEVEL=INFO

# Performance
MAX_CONCURRENT_REQUESTS=10
QUERY_TIMEOUT=30
```

## Example Questions and Responses

### Sales Analysis
**Question**: "What were my top 5 selling products last week?"

**Generated ShopifyQL**:
```sql
SELECT product_title, SUM(quantity) as units_sold 
FROM products 
JOIN order_lines ON products.id = order_lines.product_id 
JOIN orders ON order_lines.order_id = orders.id 
WHERE orders.created_at >= '2024-01-08' 
GROUP BY product_title 
ORDER BY units_sold DESC 
LIMIT 5
```

**Response**:
```
Your top 5 selling products from January 8-14:

1. Blue T-Shirt - 25 units
2. Red Hoodie - 18 units  
3. Black Jeans - 12 units
4. White Sneakers - 8 units
5. Green Hat - 6 units

Based on this data, I recommend:
1. Consider restocking Blue T-Shirts and Red Hoodies as they're your best performers
2. Focus marketing efforts on Black Jeans and White Sneakers to boost their sales
3. Monitor Green Hat performance - consider promotions if sales don't improve

Your total sales volume was 69 units with an average of 13.8 units per product.
```

### Inventory Management
**Question**: "Which products are likely to go out of stock in 7 days?"

**Response**:
```
Products at risk of stockout within 7 days:

🔴 Critical (Immediate Action Required):
- Black Jeans: 0 units (OUT OF STOCK)
- Red Hoodie: 2 units (Critical)

🟡 Warning (Monitor Closely):
- White Sneakers: 8 units (Low stock)
- Blue T-Shirt: 5 units (Low stock)

Based on your recent sales velocity:
- Red Hoodies sell 2.5 units/day - will be out in 1 day
- White Sneakers sell 1.2 units/day - will be out in 7 days
- Blue T-Shirts sell 0.8 units/day - will be out in 6 days

Recommendations:
1. Order 20 Red Hoodies immediately
2. Restock White Sneakers (15 units recommended)
3. Increase Blue T-Shirt inventory (10 units recommended)

Total estimated reorder value: $450
```

### Customer Insights
**Question**: "Which customers placed repeat orders in the last 90 days?"

**Response**:
```
Repeat customers analysis (last 90 days):

📊 Summary:
- Total customers: 47
- Repeat customers: 12 (25.5%)
- Average orders per repeat customer: 3.2
- Repeat customer revenue: $8,450 (65% of total revenue)

🏆 Top Repeat Customers:
1. john@example.com - 5 orders, $425 spent
2. jane@example.com - 4 orders, $380 spent
3. bob@example.com - 3 orders, $290 spent

💡 Insights:
- Your repeat customer rate of 25.5% is healthy but has room for improvement
- Repeat customers generate 2.5x more revenue per customer
- Focus retention efforts on customers with 2-3 orders to increase their purchase frequency

📋 Recommendations:
1. Create a loyalty program targeting repeat customers
2. Send personalized follow-up emails 30 days after purchase
3. Offer exclusive discounts to customers with 3+ orders
```

## Development

### Running Tests
```bash
# Rails API tests
cd rails_api
bundle exec rspec

# Python AI service tests  
cd python_ai_service
pytest
```

### Code Quality
```bash
# Ruby linting
bundle exec rubocop

# Python linting
flake8 .
black .
```

### Docker Development
```bash
docker-compose up --build
```

## Deployment

### Production Considerations
- Use environment-specific configuration
- Implement proper error monitoring (Sentry, etc.)
- Set up log aggregation
- Configure auto-scaling for AI service
- Implement rate limiting
- Use production-ready databases
- Set up backup strategies

### Docker Deployment
```bash
# Build images
docker build -t shopify-analytics-api ./rails_api
docker build -t shopify-analytics-ai ./python_ai_service

# Deploy with docker-compose
docker-compose -f docker-compose.prod.yml up -d
```

## Monitoring & Analytics

### Key Metrics
- Question processing time
- Success/failure rates
- LLM response quality
- API response times
- Database query performance

### Logging
Structured logging with correlation IDs for request tracing:
```json
{
  "timestamp": "2024-01-01T12:00:00Z",
  "level": "INFO",
  "correlation_id": "req_123",
  "service": "python_ai_service",
  "event": "question_processed",
  "duration_ms": 2450,
  "question": "What were my sales last week?",
  "confidence": "high"
}
```

## Security

### Shopify Integration
- OAuth 2.0 authentication
- Encrypted token storage
- Webhook signature verification
- Rate limiting per store

### API Security
- JWT-based authentication
- Input validation and sanitization
- SQL injection prevention
- CORS configuration
- Request rate limiting

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- GitHub Issues: [repository-url]/issues
- Documentation: [repository-url]/wiki
- Email: support@example.com
# shopifyAssign
