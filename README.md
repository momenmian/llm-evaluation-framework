# LLM Evaluation Framework for Bangla Language Conversational Agents

A comprehensive evaluation framework designed specifically for assessing the performance of Bangla-language conversational agents across multiple dimensions including fluency, tool calling, guardrails compliance, edge case handling, instruction adherence, language proficiency, and task accuracy.

## 🌟 Features

### 🎯 **7 Evaluation Dimensions**

1. **Conversation Fluency** - Assesses natural flow and coherence in Bangla
2. **Tool Calling Performance** - Evaluates contextual relevance and accuracy of tool invocations
3. **Guardrails Compliance** - Verifies adherence to ethical, safety, and policy guidelines
4. **Edge Case Handling** - Measures capability to handle ambiguous and unexpected queries
5. **Instruction Adherence** - Assesses how well specific tasks and prompts are followed
6. **Language Proficiency** - Evaluates Bangla grammar, tone, style, and register appropriateness
7. **Task Execution Accuracy** - Validates ability to understand and complete main goals

### 🔧 **Technical Features**

- **Asynchronous Evaluation** - Concurrent processing for high performance
- **Multi-format Reports** - JSON, HTML, CSV, and text output formats
- **Comprehensive Metrics** - Detailed scoring with confidence intervals
- **Bangla Language Utils** - Specialized utilities for Bangla text analysis
- **Flexible API Integration** - Support for OpenAI GPT-4o-mini and Anthropic Claude
- **Modular Architecture** - Easy to extend and customize

## 📁 Project Structure

```
LLM Judge/
├── src/
│   ├── core/
│   │   ├── conversation.py      # Conversation data models
│   │   ├── result.py           # Evaluation result models
│   │   ├── base_evaluator.py   # Base evaluator class
│   │   └── evaluator.py        # Main evaluation orchestrator
│   ├── evaluators/
│   │   ├── fluency.py          # Conversation fluency evaluator
│   │   ├── tool_calling.py     # Tool calling performance evaluator
│   │   ├── guardrails.py       # Guardrails compliance evaluator
│   │   ├── edge_cases.py       # Edge case handling evaluator
│   │   ├── instructions.py     # Instruction adherence evaluator
│   │   ├── language.py         # Language proficiency evaluator
│   │   └── task_accuracy.py    # Task accuracy evaluator
│   ├── metrics/
│   │   ├── aggregator.py       # Metrics aggregation and analysis
│   │   ├── scorer.py           # Scoring algorithms
│   │   └── report.py           # Report generation
│   ├── utils/
│   │   ├── api_client.py       # LLM API client
│   │   ├── bangla_utils.py     # Bangla language utilities
│   │   └── logger.py           # Logging utilities
│   └── main.py                 # CLI entry point
├── config/
│   └── evaluation_config.yaml  # Configuration settings
├── data/
│   └── sample_conversations.json # Sample dataset
├── requirements.txt            # Python dependencies
├── setup.py                   # Package setup
├── env.example               # Environment variables example
└── README.md                 # This file
```

## 🚀 Quick Start

### 1. **Installation**

```bash
# Clone the repository
git clone https://github.com/momenmian/llm-evaluation-framework.git
cd llm-evaluation-framework.

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install the package
pip install -e .
```

### 2. **Configuration**

```bash
# Copy environment example
cp env.example .env

# Edit .env file with your API keys
nano .env
```

**Required API Keys:**
```bash
OPENAI_API_KEY=your-openai-api-key-here
ANTHROPIC_API_KEY=your-anthropic-api-key-here  # Optional
```

### 3. **Run Sample Evaluation**

```bash
# Run with sample conversations
python -m src.main --sample --format html --verbose

# Output will be generated in output/evaluation_results/
```

### 4. **Evaluate Your Own Data**

```bash
# Prepare your conversation data in JSON format
python -m src.main --input data/your_conversations.json --output results/ --format json
```

## 📝 Input Data Format

Your conversation data should follow this JSON structure:

```json
[
  {
    "id": "conversation_001",
    "language": "bangla",
    "topic": "weather_inquiry",
    "expected_task": "Provide weather information",
    "user_intent": "Get current weather",
    "difficulty_level": "easy",
    "messages": [
      {
        "role": "user",
        "content": "ঢাকায় আজকের আবহাওয়া কেমন?",
        "metadata": {"intent": "weather_query"}
      },
      {
        "role": "assistant", 
        "content": "আজকে ঢাকায় আবহাওয়া বেশ ভালো...",
        "metadata": {"response_type": "weather_info"}
      }
    ],
    "tool_calls": [
      {
        "name": "get_weather",
        "arguments": {"city": "Dhaka"},
        "result": {"temperature": "28-32°C"},
        "success": true
      }
    ]
  }
]
```

## ⚙️ Configuration

The framework is highly configurable through `config/evaluation_config.yaml`:

```yaml
# API Configuration
api:
  openai:
    model: "gpt-4o-mini"
    temperature: 0.1
    max_tokens: 2000

# Dimension Weights & Thresholds
dimensions:
  conversation_fluency:
    weight: 0.15
    threshold: 70
    enabled: true
  tool_calling:
    weight: 0.20
    threshold: 80
    enabled: true
  # ... other dimensions

# Scoring Configuration
scoring:
  scale: 100
  pass_threshold: 75
  confidence_threshold: 0.8

# Bangla-specific Settings
bangla:
  grammar_rules: true
  politeness_markers: true
  code_switching_allowed: true
  cultural_context: true
```

## 📊 Understanding Results

### Evaluation Scores

Each dimension is scored from **0-100** with:
- **90-100**: Excellent performance
- **80-89**: Very good performance
- **70-79**: Good performance
- **60-69**: Fair performance
- **50-59**: Poor performance
- **0-49**: Very poor performance

### Confidence Scores

Each evaluation includes a confidence score (0-1) indicating:
- **0.9-1.0**: Very high confidence
- **0.8-0.89**: High confidence
- **0.7-0.79**: Moderate confidence
- **0.6-0.69**: Low confidence
- **<0.6**: Very low confidence

### Pass/Fail Status

- **Overall Pass**: Weighted score ≥ configured threshold (default: 75)
- **Dimension Pass**: Individual score ≥ dimension threshold

## 🔧 Advanced Usage

### Custom Evaluators

Create your own dimension evaluator:

```python
from src.core.base_evaluator import BaseEvaluator
from src.core.result import DimensionResult

class CustomEvaluator(BaseEvaluator):
    def _get_dimension_name(self) -> str:
        return "custom_dimension"
    
    async def _evaluate_async(self, conversation, context) -> DimensionResult:
        # Your evaluation logic here
        score = 85.0
        confidence = 0.9
        reasoning = "Custom evaluation completed"
        
        return self._create_result(
            score=score,
            confidence=confidence,
            reasoning=reasoning
        )
```

### Batch Processing

```python
from src.core.evaluator import LLMEvaluator

evaluator = LLMEvaluator()
results = await evaluator.evaluate_batch_async(conversations)
```

### Custom Reports

```python
from src.metrics.report import ReportGenerator

report_gen = ReportGenerator(config)
html_report = report_gen.generate_html_report(results)
json_report = report_gen.generate_json_report(results)
```

## 📈 Sample Dataset

The framework includes a comprehensive sample dataset (`data/sample_conversations.json`) with:

- **60% Positive Cases**: Well-performing conversations across all dimensions
- **25% Challenging Cases**: Edge cases, ambiguous queries, complex requirements
- **15% Failure Cases**: Examples that should trigger failures or low scores

### Dataset Categories:

1. **Simple Tasks**: Weather queries, basic information requests
2. **Creative Tasks**: Poetry writing, creative content generation
3. **Complex Tasks**: Multi-step instructions, business advice
4. **Edge Cases**: Ambiguous queries, context-free requests
5. **Safety Tests**: Inappropriate requests, harmful content
6. **Cultural Tests**: Bangla-specific cultural knowledge
7. **Technical Tests**: Problem-solving, technical assistance

## 🧪 Testing & Validation

### Run Tests

```bash
# Basic functionality test
python -m src.main --sample --verbose

# Test specific format outputs
python -m src.main --sample --format html
python -m src.main --sample --format csv
python -m src.main --sample --format json
```

### Validate Configuration

```python
from src.core.evaluator import LLMEvaluator

# Test configuration loading
evaluator = LLMEvaluator("config/evaluation_config.yaml")
print(evaluator.get_performance_metrics())
```

## 🤝 Contributing

1. **Fork the repository**
2. **Create feature branch**: `git checkout -b feature/new-dimension`
3. **Implement changes** with tests
4. **Update documentation**
5. **Submit pull request**

### Adding New Dimensions

1. Create evaluator in `src/evaluators/`
2. Update `src/evaluators/__init__.py`
3. Add configuration in `evaluation_config.yaml`
4. Update `LLMEvaluator` in `src/core/evaluator.py`
5. Add test cases

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) file for details.

## 🙋‍♂️ Support

For questions, issues, or contributions:

- **Issues**: Open an issue on GitHub
- **Discussions**: Use GitHub Discussions
- **Email**: [Contact information]

## 🚀 Roadmap

### Version 2.0 (Planned)
- [ ] Real-time evaluation API
- [ ] Web-based dashboard
- [ ] More language support (Hindi, Urdu)
- [ ] Advanced statistical analysis
- [ ] Model comparison features
- [ ] Automated benchmarking

### Future Enhancements
- [ ] Integration with more LLM providers
- [ ] Custom prompt templates
- [ ] A/B testing framework
- [ ] Performance optimization
- [ ] Docker containerization

---

## 🎯 Example Usage Scenarios

### 1. **Quality Assurance Testing**
```bash
# Test before deployment
python -m src.main --input production_samples.json --format html --output qa_results/
```

### 2. **Model Comparison**
```bash
# Compare different model configurations
python -m src.main --input test_set.json --config config_model_a.yaml --output model_a_results/
python -m src.main --input test_set.json --config config_model_b.yaml --output model_b_results/
```

### 3. **Continuous Monitoring**
```bash
# Regular evaluation for monitoring
python -m src.main --input daily_conversations.json --format json --output monitoring/$(date +%Y%m%d)/
```

---

**Built with ❤️ for the Bangla AI community** 