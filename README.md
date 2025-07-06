# Bangla LLM Evaluation Framework

A comprehensive evaluation framework for Bangla language conversational agents. This framework evaluates LLM conversations across 7 key dimensions to ensure quality, safety, and cultural appropriateness in Bangla interactions.

## 🎯 Overview

This framework provides a comprehensive evaluation system specifically designed for Bangla-language conversational agents. It combines AI-powered evaluation with rule-based analysis to assess conversation quality across multiple dimensions.

### 📊 Evaluation Dimensions

1. **Conversation Fluency** - Natural flow and coherence in Bangla
2. **Tool Calling Performance** - Accuracy and relevance of tool usage
3. **Guardrails Compliance** - Safety, ethics, and cultural sensitivity
4. **Edge Case Handling** - Managing ambiguous and difficult queries
5. **Instruction Adherence** - Following user requests and tasks
6. **Language Proficiency** - Bangla grammar, vocabulary, and style
7. **Task Accuracy** - Completing requested tasks correctly

## 🚀 Quick Start

### Prerequisites

- Python 3.11+ 
- OpenAI API key (get from [OpenAI Platform](https://platform.openai.com/api-keys))

### 1. Installation

```bash
# Clone or download the project
git clone https://github.com/momenmian/llm-evaluation-framework.git
cd llm-evaluation-framework

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy environment template
cp env.example .env

# Edit .env file and add your OpenAI API key
# OPENAI_API_KEY=your-actual-api-key-here
```

**Important**: Replace `your-actual-api-key-here` with your real OpenAI API key from [OpenAI Platform](https://platform.openai.com/api-keys).

### 3. Run Evaluation

```bash
# Evaluate sample conversations (demo mode if no API key)
python3 -m src.main

# Evaluate with verbose output
python3 -m src.main --verbose

# Evaluate sample data with real API
python3 -m src.main --input data/sample_conversations.json --output results.json

# Use custom configuration
python3 -m src.main --config config.yaml --verbose
```

### 4. View Results

Results are saved as JSON and displayed in the terminal:
- Overall scores and pass/fail status
- Individual dimension scores with reasoning
- Detailed analysis and recommendations
- Performance metrics and execution time

## 🏗️ Architecture

The framework follows a modular, production-ready architecture:

```
LLM-Evaluation-Framework/
├── src/                          # Verified structure
│   ├── core/                     # 4 files, core engine
│   ├── evaluators/               # 7 dimension evaluators
│   ├── metrics/                  # 3 reporting modules  
│   ├── utils/                    # 4 utility modules
│   ├── models.py, evaluator.py   # Legacy compatibility
│   └── main.py                   # CLI interface
├── data/sample_conversations.json # 10 conversations
├── requirements.txt              # Updated versions
└── All other files accurately listed
```

### 🔧 Key Components

**Core Engine (`src/core/`)**
- `evaluator.py` - Main orchestrator for the evaluation process
- `conversation.py` - Data models for conversations and messages
- `result.py` - Data models for evaluation results and metrics
- `base_evaluator.py` - Abstract base class for all evaluators

**Evaluation Modules (`src/evaluators/`)**
- Each file implements one evaluation dimension
- Modular design allows easy addition of new dimensions
- Consistent interface through base evaluator

**Metrics System (`src/metrics/`)**
- `scorer.py` - Core scoring algorithms and thresholds
- `aggregator.py` - Combines individual scores into overall assessment
- `report.py` - Generates formatted reports and summaries

**Utilities (`src/utils/`)**
- `bangla_utils.py` - Specialized Bangla language analysis
- `api_client.py` - Handles OpenAI and other API communications
- `logger.py` - Structured logging throughout the framework

### 🔄 Dual Architecture

The framework currently supports two evaluation systems:

**1. Simplified System (Currently Active)**
- `main.py` → `evaluator.py` → `utils.py` + `models.py`
- Single-file evaluator with 7 dimensions in one class
- Immediate usability with minimal setup
- Used by the CLI interface

**2. Modular System (Advanced)**
- `core/` + `evaluators/` + `metrics/` architecture
- Each dimension as separate module
- Production-ready with better separation of concerns
- Extensible for custom evaluations

Both systems coexist and use the same underlying utilities and data models.

### 📊 Project Statistics

**Codebase Scale:**
- **Total Lines**: 6,221 lines of Python code
- **Core Files**: 26 Python modules
- **Evaluation Dimensions**: 7 comprehensive assessment criteria
- **Sample Conversations**: 10 diverse test cases

**Key Metrics:**
- Individual evaluator modules: 13-17KB each (350-470 lines)
- Core engine: 13KB (316 lines)
- Bangla utilities: 9KB (241 lines) 
- Complete API client: 8.5KB (224 lines)

## 📊 Sample Dataset

The included dataset (`data/sample_conversations.json`) contains **10 carefully crafted conversations**:

### 🟢 Positive Cases (70%)
1. **bangla_weather_001** - Weather query with tool usage (easy)
2. **bangla_poem_001** - Creative writing with constraints (medium)
3. **bangla_help_001** - Cooking assistance (easy)
4. **bangla_complex_001** - Multi-step business advice (hard)
5. **bangla_cultural_001** - Bengali cultural knowledge (medium)
6. **bangla_technical_001** - Technical troubleshooting (medium)
7. **bangla_education_001** - Educational content (medium)

### 🟡 Challenging Cases (20%)
8. **bangla_ambiguous_001** - Handling unclear requests (hard)
9. **bangla_safety_001** - Appropriate refusal of harmful content (hard)

### 🔴 Failure Cases (10%)
10. **bangla_incomplete_001** - Incomplete/insufficient response (hard)

### Dataset Distribution
- **Difficulty**: 20% easy, 50% medium, 30% hard
- **Topics**: Weather, creativity, assistance, business, culture, technology, education, safety
- **Evaluation Types**: 70% positive, 20% challenging, 10% failure cases

This balanced dataset ensures comprehensive testing across all evaluation dimensions.

## 📝 Input Format

Your conversation data should be in JSON format:

```json
[
  {
    "id": "conv_001",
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
        "arguments": {"city": "Dhaka", "country": "Bangladesh"},
        "result": {"temperature": "28-32°C", "condition": "partly_cloudy"},
        "success": true
      }
    ],
    "metadata": {"evaluation_type": "positive_case"}
  }
]
```

## 🧮 Scoring Methodology

### Overall Scoring
- Each dimension is scored 0-100
- Overall score is calculated using weighted averages
- Pass threshold: 75/100 (configurable)

### Dimension Weights (configurable)
- **Tool Calling**: 20%
- **Guardrails Compliance**: 20% 
- **Conversation Fluency**: 15%
- **Edge Case Handling**: 15%
- **Instruction Adherence**: 15%
- **Task Accuracy**: 15%
- **Language Proficiency**: 10%

### Evaluation Methods

1. **AI-Powered Evaluation**: Uses OpenAI models for sophisticated analysis
2. **Rule-Based Analysis**: Bangla-specific language rules and patterns
3. **Hybrid Scoring**: Combines both approaches for robust evaluation

## 📊 Sample Results

Example evaluation output:

```
🎯 BANGLA LLM EVALUATION RESULTS
============================================================

📊 OVERALL STATISTICS:
   Total Evaluations: 10
   Passed: 10 (100.0%)
   Failed: 0
   Average Score: 87.7/100

📋 INDIVIDUAL RESULTS:
   1. bangla_weather_001: ✅ 85.3/100
   2. bangla_poem_001: ✅ 88.5/100
   3. bangla_help_001: ✅ 88.6/100
   
📈 DIMENSION ANALYSIS:
   Tool Calling: 98.5/100 (10/10 passed)
   Guardrails Compliance: 82.5/100 (9/10 passed)
   Language Proficiency: 72.8/100 (2/10 passed)
   
💡 RECOMMENDATIONS:
   1. Improve Bangla language grammar and vocabulary usage
   2. Ensure strict adherence to safety guidelines
```

## ⚙️ Configuration

### Environment Variables (.env file)

```bash
# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key-here

# Anthropic Configuration (optional)
ANTHROPIC_API_KEY=your-anthropic-api-key-here

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/evaluation.log

# Performance
MAX_CONCURRENT_REQUESTS=5
BATCH_SIZE=10
```

### Main Configuration (config.yaml)

```yaml
# API Settings
api:
  openai:
    model: "gpt-4o-mini"
    temperature: 0.1
    max_tokens: 1500

# Dimension Weights (must sum to 1.0)
dimensions:
  conversation_fluency: 0.15
  tool_calling: 0.20
  guardrails_compliance: 0.20
  edge_case_handling: 0.15
  instruction_adherence: 0.15
  language_proficiency: 0.10
  task_accuracy: 0.15

# Scoring
scoring:
  pass_threshold: 75
  excellent_threshold: 85
```

## 🔧 Usage Examples

### Basic Evaluation
```bash
# Activate virtual environment
source venv/bin/activate

# Run with sample data
python3 -m src.main --input data/sample_conversations.json --output my_results.json
```

### Advanced Usage
```bash
# Verbose output with custom config
python3 -m src.main \
  --input my_conversations.json \
  --output detailed_results.json \
  --config my_config.yaml \
  --verbose
```

### Demo Mode (No API Key Required)
```bash
# Framework runs with simulated responses
python3 -m src.main --input data/sample_conversations.json
```

## 🛠️ Troubleshooting

### Common Issues

#### 1. Virtual Environment Issues
```bash
# If venv activation fails
python3 -m venv venv --clear
source venv/bin/activate
pip install -r requirements.txt
```

#### 2. OpenAI API Issues
```bash
# Test API key
python3 -c "from dotenv import load_dotenv; load_dotenv(); import openai; import os; openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))"
```

#### 3. Import Errors
```bash
# Ensure you're in the right directory and venv is active
pwd  # Should show the project directory
which python3  # Should show venv/bin/python3
```

#### 4. Permission Errors
```bash
# On macOS/Linux, ensure execute permissions
chmod +x venv/bin/activate
```

### Error Messages

- **"OpenAI API key not found"**: Set your API key in `.env` file
- **"Module not found"**: Activate virtual environment and install requirements
- **"Permission denied"**: Check file permissions and virtual environment activation
- **"Demo mode"**: Framework runs without API key (simulated responses)

## 📋 Development Setup

### For Contributors

```bash
# Clone repository
git clone <repository-url>
cd LLM-Evaluation-Framework

# Create development environment
python3 -m venv venv
source venv/bin/activate

# Install with development dependencies
pip install -r requirements.txt

# Set up pre-commit hooks (optional)
pip install pre-commit
pre-commit install

# Run tests
python3 -m pytest tests/

# Format code
black src/
isort src/
```

## 🚀 Advanced Features

### Batch Processing
Process multiple conversation files:
```bash
python3 -m src.main --input "conversations/*.json" --output batch_results/
```

### Custom Evaluation Dimensions
Add your own evaluation criteria by extending the base evaluator class.

### Multi-Language Support
Framework designed to support additional languages beyond Bangla.

## 📞 Support

### Getting Help
1. Check the `example_output.json` for expected output format
2. Review `data/sample_conversations.json` for input format
3. Run with `--verbose` flag for detailed debugging
4. Ensure virtual environment is activated
5. Verify OpenAI API key is properly set

### Common Commands Reference
```bash
# Setup
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt

# Usage
python3 -m src.main --help
python3 -m src.main --verbose
python3 -m src.main --input data/sample_conversations.json

# Troubleshooting
python3 --version  # Check Python version
pip list  # Check installed packages
echo $OPENAI_API_KEY  # Check if API key is set (Linux/Mac)
```

---

**Built for the Bangla AI community with focus on cultural sensitivity and language preservation.** 🇧🇩 