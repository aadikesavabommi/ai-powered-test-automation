
# AI-Powered Test Automation Platform

[![AI Test Automation CI](https://github.com/aadikesavabommi/ai-powered-test-automation/actions/workflows/ai-tests.yml/badge.svg)](https://github.com/aadikesavabommi/ai-powered-test-automation/actions/workflows/ai-tests.yml)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Tests](https://img.shields.io/badge/Tests-196%20Passed-brightgreen)
![Coverage](https://img.shields.io/badge/Coverage-98%25-brightgreen)
![License](https://img.shields.io/badge/License-MIT-yellow)

A Python-based test automation platform that converts software requirements into structured test cases, validates generated scenarios, executes REST API tests, and provides failure analysis through an interactive Streamlit dashboard.

I built this project to explore how AI can support software testing while maintaining structured validation, controlled execution, human approval, and reliable automated testing.

## Features

- Requirement-based test case generation
- Positive, negative, and boundary test scenarios
- Structured AI output validation using Pydantic
- REST API execution with human approval
- Automated failure classification and troubleshooting suggestions
- Mock AI provider and optional OpenAI integration
- SQLite-based execution history
- Interactive Streamlit dashboard
- Automated smoke and regression testing
- HTML test reports and code coverage reports
- GitHub Actions CI/CD integration

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application and automation development |
| OpenAI SDK | Optional live AI integration |
| Pydantic | Data models and structured validation |
| Requests | REST API execution |
| Streamlit | Interactive dashboard |
| SQLite | Execution history and result storage |
| Pytest | Automated framework testing |
| Pytest-cov | Statement and branch coverage |
| Pytest-html | HTML test reporting |
| GitHub Actions | Continuous integration |
| Linux / WSL | Development environment |
| Git | Version control |

## Architecture

```mermaid
flowchart TD
    A[Software Requirement] --> B[AI Test Generator]
    B --> C{AI Provider}
    C --> D[Mock Provider]
    C --> E[OpenAI Provider]
    D --> F[Structured Test Cases]
    E --> F
    F --> G[Pydantic and Test Suite Validation]
    G --> H[Human Review and Approval]
    H --> I[REST API Executor]
    I --> J[Test Results]
    J --> K[Metrics and Reporting]
    J --> L[Failure Analysis]
    J --> M[SQLite Database]
    K --> N[Streamlit Dashboard]
    L --> N
    M --> N
```

## Application Workflow

1. Enter a software requirement and acceptance criteria.
2. Generate structured test cases using the configured AI provider.
3. Validate test case structure, identifiers, endpoints, and duplicate scenarios.
4. Review and approve the generated test suite.
5. Execute supported REST API requests.
6. Compare actual responses against expected results.
7. Calculate execution metrics and store results in SQLite.
8. Analyze unsuccessful tests and review troubleshooting suggestions.

## Dashboard

The application contains five pages:

| Page | Functionality |
|---|---|
| Dashboard | Execution statistics, result distribution, and pass rate trends |
| Generate Tests | Requirement input, test generation, validation, and JSON export |
| Execute Tests | Human approval, API execution, and detailed results |
| Failure Analysis | Failure classification and recommended troubleshooting actions |
| Execution History | Previously stored test runs and result exports |

## Test Coverage

The framework contains 196 automated tests covering application logic, validation, API execution, storage, AI provider integration, and dashboard workflows.

| Test Module | Test Cases |
|---|---:|
| Requirement validation | 14 |
| Data models | 22 |
| Test suite validation | 21 |
| Test generation | 10 |
| API execution | 20 |
| Execution metrics | 9 |
| Database repository | 10 |
| Failure analysis | 17 |
| OpenAI provider integration | 21 |
| Configuration validation | 20 |
| Integration workflows | 2 |
| Streamlit dashboard | 30 |
| **Total** | **196** |

## Verified Results

### Local Testing

| Metric | Result |
|---|---:|
| Regression tests | 196 passed |
| Smoke tests | 46 passed |
| Failed tests | 0 |
| Pass rate | 100% |
| Combined statement and branch coverage | 98% |
| Regression execution with coverage | 12.30 seconds |
| Smoke execution | 2.51 seconds |
| Statements covered | 738 / 748 |

These results were recorded during local development. Execution times may vary depending on the environment.

### Coverage Improvements

Additional tests were implemented for configuration validation, provider selection, dashboard interactions, and failure handling.

| Module | Initial | Final |
|---|---:|---:|
| Configuration | 58% | 100% |
| Test generator | 74% | 100% |
| Test executor | 95% | 100% |
| Failure analyzer | 79% | 100% |
| Test generation dashboard | 38% | 99% |
| Test execution dashboard | 13% | 97% |
| Failure analysis dashboard | 13% | 97% |
| **Overall coverage** | **72%** | **98%** |

The combined coverage improved by 26 percentage points.

The smoke suite contains 46 critical tests, reducing the number of test executions required for initial validation by 76.53% compared with the full regression suite.

## Sample API Test Scenarios

The default mock requirement validates post retrieval using the public JSONPlaceholder REST API.

| Test ID | Endpoint | Category | Expected Status |
|---|---|---|---:|
| TC001 | /posts/1 | Positive | 200 |
| TC002 | /posts/99999 | Negative | 404 |
| TC003 | /posts/0 | Boundary | 404 |
| TC004 | /posts/100 | Boundary | 200 |
| TC005 | /posts/101 | Boundary | 404 |

Response validation also checks configured JSON fields and expected values.

The sample suite was manually executed against the public API during development. Automated framework tests use mocked HTTP responses to remain repeatable and independent of external service availability.

## Failure Analysis

The platform classifies unsuccessful executions into categories such as:

- HTTP status code mismatch
- Response value mismatch
- Missing response fields
- Invalid response format
- Request timeout
- Connection error
- Unexpected redirect
- Unknown execution failure

Each analysis includes a severity level, failure summary, possible causes, and recommended troubleshooting actions.

These suggestions assist investigation and do not represent confirmed root causes.

## Project Structure

```text
ai-powered-test-automation/
├── .github/
│   └── workflows/
│       └── ai-tests.yml
├── ai/
│   ├── mock_provider.py
│   ├── mock_failure_analyzer.py
│   ├── openai_provider.py
│   └── openai_failure_analyzer.py
├── config/
│   └── settings.py
├── core/
│   ├── test_generator.py
│   ├── test_validator.py
│   ├── test_executor.py
│   ├── failure_analyzer.py
│   └── metrics.py
├── dashboard/
│   ├── overview.py
│   ├── generate_tests.py
│   ├── execute_tests.py
│   ├── failure_analysis.py
│   └── execution_history.py
├── models/
│   ├── requirement.py
│   ├── test_case.py
│   ├── test_result.py
│   └── failure_analysis.py
├── prompts/
│   └── test_generation.py
├── storage/
│   ├── database.py
│   └── repository.py
├── test_data/
│   ├── post_requirement.json
│   └── mock_test_cases.json
├── tests/
├── .env.example
├── .gitignore
├── app.py
├── conftest.py
├── pytest.ini
├── requirements.txt
├── LICENSE
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.12
- Git
- Linux or Windows with WSL recommended
- Internet access for manual API execution

An OpenAI API key is not required for mock mode or automated testing.

### 1. Clone the repository

```bash
git clone https://github.com/aadikesavabommi/ai-powered-test-automation.git
cd ai-powered-test-automation
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the environment

```bash
cp .env.example .env
```

Default configuration:

```env
AI_MODE=mock
OPENAI_API_KEY=
OPENAI_MODEL=
API_BASE_URL=https://jsonplaceholder.typicode.com
REQUEST_TIMEOUT=15
DATABASE_PATH=storage/results.db
LOG_LEVEL=INFO
```

### 5. Start the application

```bash
python -m streamlit run app.py
```

Open the application at:

```text
http://localhost:8501
```

## AI Provider Modes

### Mock Mode

Mock mode is the default configuration.

It uses predefined test cases for the included sample requirement and rule-based failure analysis. This allows the application to be demonstrated without API credentials or paid AI services.

Mock mode does not dynamically generate test cases for arbitrary requirements.

### Live Mode

The platform also includes an optional OpenAI provider for test generation and failure analysis.

To enable it, configure the private `.env` file:

```env
AI_MODE=live
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=your_supported_model
```

Live provider integration has been tested using mocked SDK responses. Actual live model inference has not been verified.

Live usage requires a valid API key, an accessible model, and may incur API charges.

Never commit API credentials to version control.

## Running Automated Tests

Create the output directories:

```bash
mkdir -p reports logs
```

### Run all tests

```bash
python -m pytest -v
```

### Run smoke tests

```bash
python -m pytest -m smoke -v
```

### Run regression tests

```bash
python -m pytest -m regression -v
```

### Generate HTML test reports

```bash
python -m pytest -m regression \
  --html=reports/regression_report.html \
  --self-contained-html
```

### Generate code coverage reports

```bash
python -m pytest -m regression \
  --cov=ai \
  --cov=core \
  --cov=models \
  --cov=storage \
  --cov=config \
  --cov=prompts \
  --cov=dashboard \
  --cov=app \
  --cov-branch \
  --cov-fail-under=90 \
  --cov-report=term-missing \
  --cov-report=html \
  --cov-report=xml
```

Generated reports:

```text
reports/regression_report.html
htmlcov/index.html
coverage.xml
logs/pytest.log
```

## CI/CD Pipeline

GitHub Actions automatically runs the testing workflow on pushes and pull requests targeting the main branch. Manual execution is also supported.

The pipeline performs:

1. Repository checkout
2. Python environment setup
3. Dependency installation
4. Smoke testing
5. Full regression testing
6. Coverage validation with a 90% minimum quality gate
7. Test report and coverage artifact upload

The workflow runs in mock mode without requiring OpenAI credentials.

The first GitHub Actions workflow completed successfully in 1 minute and 2 seconds, producing a downloadable `ai-test-results` artifact.

Reports are retained for 30 days.

## Execution Safety

AI-generated test cases are validated before execution.

The current executor:

- Restricts requests to the configured trusted JSONPlaceholder base URL.
- Supports read-only GET requests for allowed post endpoints.
- Rejects external URLs and unsupported endpoint patterns.
- Rejects request bodies for GET operations.
- Disables automatic HTTP redirects.
- Uses bounded request timeouts.
- Requires human approval through the dashboard before execution.

Structural validation does not guarantee that AI-generated test cases are logically correct or cover every acceptance criterion. Human review remains necessary.

## Limitations and Future Improvements

This project is a portfolio implementation rather than a production testing service.

Current limitations include:

- Execution is restricted to supported JSONPlaceholder GET endpoints.
- Mock generation supports the predefined sample requirement only.
- Live OpenAI inference has not been verified.
- Failure analysis suggestions require further investigation.
- Some dashboard error-handling paths remain uncovered.

Potential improvements include:

- Support for additional approved REST API endpoints
- Requirement-to-test traceability
- AI-generated test quality evaluation
- Persistent failure analysis history
- Docker-based deployment
- Authentication and multi-user support

## Author

**Aadi Kesava Bommi**

Software Test Automation | SDET | Network Automation

GitHub: [aadikesavabommi](https://github.com/aadikesavabommi)

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
