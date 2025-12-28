# AI-Powered Shopify Analytics Architecture

## System Overview

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI[Web Dashboard / Mobile App]
        CLI[CLI Tools]
        WEB[Webhook Receivers]
    end

    subgraph "Load Balancer & Security"
        LB[NGINX Load Balancer]
        WAF[Web Application Firewall]
        SSL[SSL/TLS Termination]
    end

    subgraph "Rails API Gateway (Port 3000)"
        RAILS[Shopify Analytics API]
        
        subgraph "Controllers"
            AUTH[AuthController]
            QCONT[QuestionsController]
            HEALTH[HealthController]
        end
        
        subgraph "Services"
            OAUTH[ShopifyAuthService]
            PYAI[PythonAIService]
        end
        
        subgraph "Models"
            USER[User Model]
            QUESTION[Question Model]
        end
        
        subgraph "Jobs"
            QJOB[QuestionProcessingJob]
        end
    end

    subgraph "Background Processing"
        REDIS[(Redis Queue)]
        SIDEKIQ[Sidekiq Workers]
    end

    subgraph "Python AI Service (Port 8000)"
        FASTAPI[FastAPI Application]
        
        subgraph "Services"
            LLM[LLM Service]
            SQLGEN[ShopifyQL Generator]
            SHOPAPI[Shopify API Client]
            QPROC[Question Processor]
        end
        
        subgraph "Models"
            SCHEMAS[Data Schemas]
        end
    end

    subgraph "Data Layer"
        PG[(PostgreSQL)]
        RC[(Redis Cache)]
    end

    subgraph "External APIs"
        SHOPIFY[Shopify API]
        OPENAI[OpenAI GPT-4]
        ANTHROPIC[Anthropic Claude]
    end

    %% User Interface Connections
    UI --> LB
    CLI --> LB
    WEB --> LB
    
    %% Load Balancer Connections
    LB --> WAF
    WAF --> SSL
    SSL --> RAILS
    
    %% Rails Internal Connections
    RAILS --> AUTH
    RAILS --> QCONT
    RAILS --> HEALTH
    RAILS --> OAUTH
    RAILS --> PYAI
    RAILS --> USER
    RAILS --> QUESTION
    RAILS --> QJOB
    
    %% Background Processing
    QJOB --> REDIS
    REDIS --> SIDEKIQ
    
    %% Rails to Python Communication
    PYAI --> FASTAPI
    
    %% Python Internal Connections
    FASTAPI --> LLM
    FASTAPI --> SQLGEN
    FASTAPI --> SHOPAPI
    FASTAPI --> QPROC
    FASTAPI --> SCHEMAS
    
    %% Data Layer Connections
    USER --> PG
    QUESTION --> PG
    SIDEKIQ --> PG
    RC --> PG
    
    %% External API Connections
    OAUTH --> SHOPIFY
    SHOPAPI --> SHOPIFY
    LLM --> OPENAI
    LLM --> ANTHROPIC
    
    %% Caching
    FASTAPI --> RC
    RAILS --> RC
```

## Component Architecture

### 1. Rails API Gateway
**Purpose**: Central authentication, request validation, and orchestration

**Key Components**:
- **AuthController**: Handles Shopify OAuth flow and JWT token generation
- **QuestionsController**: Manages question submission and status tracking
- **HealthController**: Provides health check endpoints
- **ShopifyAuthService**: Manages Shopify OAuth tokens and webhooks
- **PythonAIService**: Handles communication with AI service
- **QuestionProcessingJob**: Async job processing with Sidekiq

**Responsibilities**:
- ✅ Shopify OAuth 2.0 authentication
- ✅ Request validation and rate limiting
- ✅ JWT token management
- ✅ Async job orchestration
- ✅ Response formatting and error handling
- ✅ Request/response logging

### 2. Python AI Service
**Purpose**: Natural language processing and ShopifyQL generation

**Key Components**:
- **LLM Service**: Handles OpenAI/Anthropic API calls
- **ShopifyQL Generator**: Creates optimized ShopifyQL queries
- **Shopify API Client**: Executes queries against Shopify
- **Question Processor**: Converts data to business insights

**Responsibilities**:
- ✅ Intent classification and question understanding
- ✅ ShopifyQL query generation and validation
- ✅ Data retrieval and processing
- ✅ Business intelligence and insights generation
- ✅ Natural language response formatting

### 3. Data Flow Architecture

```mermaid
sequenceDiagram
    participant U as User
    participant R as Rails API
    participant J as Background Job
    participant P as Python AI
    participant S as Shopify API
    participant DB as Database

    U->>R: POST /questions (Natural Language)
    R->>DB: Store question (pending)
    R->>J: Queue processing job
    R->>U: Return question ID

    J->>P: Process question
    P->>S: Get store data
    P->>P: Generate ShopifyQL
    P->>S: Execute query
    P->>P: Process results
    P->>J: Return processed answer

    J->>DB: Update question (completed)
    U->>R: GET /questions/:id
    R->>DB: Retrieve results
    R->>U: Return answer + insights
```

## Security Architecture

### Authentication Flow
```mermaid
sequenceDiagram
    participant U as User
    participant S as Shopify
    participant R as Rails API
    participant DB as Database

    U->>R: GET /auth/shopify?shop=store.myshopify.com
    R->>S: OAuth authorize request
    S->>U: Show Shopify auth page
    U->>S: Authorize app
    S->>R: OAuth callback with code
    R->>S: Exchange code for access token
    S->>R: Return access token
    R->>DB: Store user + token
    R->>U: Return JWT token
```

### Request Security
- **JWT Token Authentication**: All API requests require valid JWT
- **OAuth 2.0**: Secure Shopify store connection
- **HTTPS Only**: All communications encrypted
- **Rate Limiting**: Prevent API abuse
- **Input Validation**: Sanitize all user inputs
- **Webhook Verification**: Validate Shopify webhook signatures

## Data Architecture

### Database Schema
```sql
-- Users table (Shopify store connections)
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    shop_domain VARCHAR UNIQUE NOT NULL,
    shopify_access_token TEXT NOT NULL,
    shopify_scope TEXT,
    shopify_expires_at TIMESTAMP,
    status INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Questions table (Analytics requests)
CREATE TABLE questions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    store_id VARCHAR NOT NULL,
    question_text TEXT NOT NULL,
    answer TEXT,
    generated_query TEXT,
    error_message TEXT,
    status INTEGER DEFAULT 0,
    confidence VARCHAR(20),
    processing_started_at TIMESTAMP,
    processing_completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### Caching Strategy
- **Redis Cache**: Store frequently accessed data
  - User sessions and tokens
  - Processed question results
  - Shopify API rate limit data
  - Generated ShopifyQL queries (for similar questions)

## Deployment Architecture

### Development Environment
```mermaid
graph LR
    DEV[Developer Machine] --> DC[Docker Compose]
    DC --> RAILS[Rails API:3000]
    DC --> PYTHON[Python AI:8000]
    DC --> PG[(PostgreSQL:5432)]
    DC --> RC[(Redis:6379)]
```

### Production Environment
```mermaid
graph TB
    subgraph "Load Balancer"
        LB[NGINX]
    end
    
    subgraph "Application Servers (3x)"
        A1[Rails API]
        A2[Rails API]
        A3[Rails API]
    end
    
    subgraph "AI Servers (2x)"
        AI1[Python AI]
        AI2[Python AI]
    end
    
    subgraph "Database Cluster"
        PG_MASTER[(PostgreSQL Master)]
        PG_SLAVE[(PostgreSQL Replica)]
    end
    
    subgraph "Cache Cluster"
        RC1[(Redis)]
        RC2[(Redis)]
    end
    
    subgraph "Queue System"
        REDIS_Q[(Redis Queue)]
        WORKERS[Sidekiq Workers]
    end
    
    LB --> A1
    LB --> A2
    LB --> A3
    
    A1 --> AI1
    A2 --> AI2
    A3 --> AI1
    
    A1 --> PG_MASTER
    A2 --> PG_MASTER
    A3 --> PG_MASTER
    
    AI1 --> PG_SLAVE
    AI2 --> PG_SLAVE
    
    A1 --> RC1
    A2 --> RC2
    A3 --> RC1
    
    A1 --> REDIS_Q
    A2 --> REDIS_Q
    A3 --> REDIS_Q
    
    REDIS_Q --> WORKERS
```

## Performance Architecture

### Scalability Considerations
1. **Horizontal Scaling**: Add more Rails and Python instances
2. **Database Optimization**: Read replicas for analytics queries
3. **Caching Layers**: Redis for session and result caching
4. **Background Processing**: Sidekiq for async job processing
5. **CDN Integration**: Static assets and API response caching

### Performance Metrics
- **API Response Time**: < 200ms for cached requests
- **Question Processing**: 1-5 seconds for complex queries
- **Database Queries**: < 100ms for standard operations
- **Shopify API Calls**: Optimized with intelligent batching

## Monitoring & Observability

### Application Monitoring
- **Health Checks**: Endpoint monitoring for all services
- **Performance Metrics**: Response times, throughput, error rates
- **Business Metrics**: Question success rates, user engagement
- **Infrastructure Metrics**: CPU, memory, disk usage

### Logging Strategy
- **Structured Logging**: JSON format with correlation IDs
- **Log Aggregation**: Centralized logging with ELK stack
- **Error Tracking**: Automated error reporting and alerting
- **Audit Trails**: Complete request/response logging

## Error Handling & Resilience

### Error Handling Strategy
```mermaid
graph TD
    ERROR[Error Occurs] --> TYPE{Error Type}
    
    TYPE -->|Network| RETRY[Retry with Backoff]
    TYPE -->|Validation| BAD_REQ[Return 400 Bad Request]
    TYPE -->|Auth| UNAUTH[Return 401 Unauthorized]
    TYPE -->|Rate Limit| RATE_LIMIT[Return 429 Rate Limited]
    TYPE -->|Server Error| FALLBACK[Fallback Response]
    
    RETRY --> SUCCESS[Success?]
    SUCCESS -->|Yes| RESPOND[Respond to User]
    SUCCESS -->|No| FALLBACK
    
    FALLBACK --> GRACEFUL[Graceful Degradation]
    GRACEFUL --> RESPOND
```

### Resilience Patterns
- **Circuit Breaker**: Prevent cascade failures
- **Bulkhead Isolation**: Isolate failures by service
- **Timeout Management**: Prevent request hanging
- **Graceful Degradation**: Fallback to cached data when possible

## Development Workflow

### Code Organization
```
shopify_analytics/
├── rails_api/                 # Ruby on Rails API
│   ├── app/
│   │   ├── controllers/       # API controllers
│   │   ├── models/           # Data models
│   │   ├── services/         # Business logic
│   │   ├── jobs/             # Background jobs
│   │   └── middleware/       # Custom middleware
│   ├── lib/
│   │   ├── shopify/          # Shopify integration
│   │   └── auth/             # Authentication logic
│   └── config/               # Configuration files
├── python_ai_service/         # FastAPI AI service
│   ├── app/
│   │   ├── services/         # AI processing services
│   │   ├── models/           # Data models
│   │   └── utils/            # Utility functions
│   └── main.py               # FastAPI application
├── docs/                     # Documentation
├── examples/                 # Code examples
└── docker/                   # Docker configuration
```

### Testing Strategy
- **Unit Tests**: Individual component testing
- **Integration Tests**: API endpoint testing
- **Contract Tests**: Service communication validation
- **End-to-End Tests**: Full workflow testing
- **Load Tests**: Performance validation

## Security Considerations

### Data Protection
- **Encryption at Rest**: Database and file encryption
- **Encryption in Transit**: TLS for all communications
- **Token Security**: Secure JWT and OAuth token handling
- **Data Minimization**: Only store necessary information
- **Access Controls**: Role-based permissions

### Compliance
- **GDPR Compliance**: Data privacy and user rights
- **SOC 2**: Security controls and monitoring
- **PCI DSS**: Payment data protection (if applicable)
- **Shopify Security**: Adherence to Shopify API security standards

This architecture provides a robust, scalable, and secure foundation for the AI-powered Shopify analytics application, enabling natural language business intelligence queries with enterprise-grade reliability and performance.
