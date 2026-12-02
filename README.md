# LLM-Powered File System Assistant

A Python command-line assistant that uses LLM function calling to read, list, search, and write files within a controlled project workspace. It supports PDF, TXT, and DOCX resume extraction and can perform multiple file operations based on natural-language instructions.

## 1. Project Overview

The LLM-Powered File System Assistant connects a large language model (LLM) to a set of controlled Python file-system tools.

Users can interact with their local files using natural language instead of manually executing file operations.

The assistant supports four core operations:

- Read files:Extract content and metadata from PDF, TXT, and DOCX files.
- List files:List files in a directory, with optional extension filtering.
- Search files:Search for keywords using case-insensitive matching and return relevant context.
- Write files:Create or update text-based output files and automatically create missing directories.

The application uses structured function-calling schemas so the LLM can select and invoke the appropriate Python functions.

## 2. Project Objectives

- Build a natural-language interface for local file operations.
- Integrate an LLM using structured function calling.
- Support multiple file formats, including PDF, TXT, and DOCX.
- Allow the LLM to perform multiple sequential tool calls.
- Generate and save summaries based on resume contents.
- Restrict file operations to a controlled project workspace.
- Handle errors safely without executing arbitrary code or system commands.

## 3. Architecture and Execution Flow

The project separates the command-line interface, LLM orchestration, and file-system operations.

### Execution flow

1. `main.py` loads environment variables and starts the interactive command-line interface.
2. `llm_file_assistant.py` sends the user's natural-language request and structured JSON-schema tool definitions to an OpenAI-compatible Chat Completions API.
3. The LLM determines which tool or tools are required.
4. Python validates the requested function name and arguments against an explicit allow-list.
5. The corresponding function in `fs_tools.py` executes the requested file operation.
6. Tool results are returned to the LLM.
7. The LLM can request additional tool calls or generate a final natural-language response.
8. Generated summaries can be saved in the project's `output/` directory.

### Main components

| Component | Responsibility |
|---|---|
| `main.py` | Loads configuration and manages the interactive CLI |
| `llm_file_assistant.py` | Handles LLM communication, structured tool calling, and sequential execution |
| `fs_tools.py` | Implements controlled file-system operations |
| `tests/` | Contains automated tests for file tools |

## 4. Project Structure

```text
file-system-assistant/
│
├── fs_tools.py
├── llm_file_assistant.py
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── resumes/
│   ├── resume_01.txt
│   ├── resume_02.txt
│   ├── resume_03.txt
│   ├── resume_04.docx
│   ├── resume_05.docx
│   ├── resume_06.pdf
│   └── resume_07.pdf
│
├── output/
│   ├── .gitkeep
│   ├── candidate_summary.txt
│   └── resume_06_summary.txt
│
└── tests/
    └── test_fs_tools.py
```

## 5. Requirements

- Python 3.10 or newer.
- An API key for an OpenAI-compatible LLM provider.
- Internet access for API communication and initial dependency installation.
- VS Code or another Python-compatible development environment.

## 6. Installation and Setup

### Windows / VS Code setup

Open the project folder in VS Code and launch the integrated PowerShell terminal.

If creating a new virtual environment, run:

```powershell
py -3.11 -m venv venv
```

Activate the virtual environment:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

Upgrade pip and install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Environment configuration

Create a `.env` file in the project root.

For the tested OpenRouter configuration, use:

```dotenv
OPENAI_API_KEY=your_actual_api_key
OPENAI_BASE_URL=https://openrouter.ai/api/v1
OPENAI_MODEL=openai/gpt-4o-mini
```

The application uses the OpenAI Python SDK with an OpenAI-compatible API endpoint.

For direct OpenAI API access, configure your OpenAI API key and an available model. The default OpenAI endpoint can be used when `OPENAI_BASE_URL` is not specified.

**Important security notes:**

- Replace the placeholder with your own valid API key.
- Never hardcode API credentials in Python files.
- Never upload `.env` to a public repository.
- The `.env` file is excluded through `.gitignore`.
- Ensure the configured model supports tool/function calling.

## 7. Running the Application

Activate the virtual environment and run:

```powershell
python main.py
```

The application starts an interactive command-line session:

```text
LLM File Assistant (type 'exit' to quit)

You:
```

Enter a natural-language request at the `You:` prompt.

Type `exit` to close the application.

### Example queries

**1. List all resumes**

```text
List all resumes in the resumes folder.
```

**2. List only PDF files**

```text
List only PDF resumes in resumes.
```

**3. Read a text resume**

```text
Read resumes/resume_03.txt and summarize the candidate's experience.
```

**4. Search for a keyword**

```text
Find Python in resumes/resume_01.txt.
```

**5. Read multiple resumes and create a consolidated summary**

```text
Read all resumes and create a consolidated summary in output/all_candidates.md.
```

**6. Read and summarize a PDF resume**

```text
Read resumes/resume_06.pdf and save a summary in output/resume_06_summary.txt.
```

**7. Filter candidates using multiple skills**

```text
Find candidates who have both Python and Machine Learning explicitly listed in their resumes. Include only candidates who satisfy both conditions and save the results in output/candidate_summary.txt.
```

All file paths should be relative to the project workspace. File operations are restricted to the configured project directory.

## 8. File-System Tool Reference

The project implements four Python functions in `fs_tools.py`.

| Function | Parameters | Description |
|---|---|---|
| `read_file(filepath)` | `filepath: str` | Reads supported files and returns extracted content and metadata |
| `list_files(directory, extension=None)` | `directory: str`, optional `extension: str` | Lists files and returns file metadata, with optional extension filtering |
| `write_file(filepath, content)` | `filepath: str`, `content: str` | Writes content to a file and creates missing parent directories |
| `search_in_file(filepath, keyword)` | `filepath: str`, `keyword: str` | Performs case-insensitive keyword searches and returns matching context |

### Supported input formats

- `.txt`
- `.pdf`
- `.docx`

### Supported output formats

- `.txt`
- `.md`
- `.csv`
- `.json`

Each file tool returns JSON-compatible results containing success or error information and relevant file details.

## 9. LLM Function Calling

The LLM integration is implemented in `llm_file_assistant.py`.

The module provides:

- Structured JSON-schema definitions for available tools.
- Natural-language request interpretation.
- Tool selection by the LLM.
- Python-side validation of tool names and arguments.
- Execution through an explicit function allow-list.
- Tool-result submission back to the LLM.
- Support for multiple sequential tool calls.
- A maximum tool-round limit to prevent unbounded execution.
- Friendly final responses and error handling.

The LLM does not directly access the operating system. It can only request the explicitly registered file operations.

## 10. Automated Testing

The file-system tools can be tested independently without an API key.

Run the following command from the project root:

```powershell
pytest -v
```

### Test coverage

The automated test suite covers:

1. Reading TXT files and checking metadata.
2. Reading DOCX files.
3. Reading PDF files.
4. Listing files and filtering by extension.
5. Writing files and automatically creating parent directories.
6. Case-insensitive keyword searching and returning context.
7. Handling missing files and empty search keywords.
8. Rejecting paths outside the permitted workspace.

### Test results

The project test suite completed successfully:

```text
8 passed in 0.57s
```

These tests validate the file-system functionality. Live LLM function selection and sequential tool execution require a valid API configuration and are demonstrated manually.

## 11. Error Handling

The application handles common file-operation and API errors.

Examples include:

- Missing files or directories.
- Unsupported file extensions.
- Empty search keywords.
- Invalid file paths.
- Permission-related errors.
- File parsing and extraction errors.
- Invalid or unavailable API credentials.
- LLM tool-call errors.
- Maximum tool-round limit reached.

File tools return structured success/error information rather than intentionally exposing raw tracebacks to the LLM.

## 12. Security Considerations

Security is an important part of the implementation.

- API credentials are loaded through environment variables.
- `.env` is excluded from source control.
- Only explicitly registered tools are available to the LLM.
- Arbitrary Python execution is not exposed.
- Shell commands and operating-system commands are not available as tools.
- File paths are resolved and restricted to the project workspace.
- Paths attempting to escape the workspace, including through `..` or symlinks, are rejected.
- File writes are restricted to supported text-oriented output extensions.
- Generated summaries should be reviewed before external sharing.

The sample resumes contain fictional candidate information and use reserved `example.test` email addresses.

## 13. Demo Video Plan (2–3 Minutes)

The following demonstration covers the main assignment requirements.

| Time | Screen action | Suggested narration |
|---|---|---|
| 0:00–0:20 | Show the project structure in VS Code | "This project is an LLM-powered file-system assistant. It connects natural-language requests to four controlled Python file tools." |
| 0:20–0:40 | Open `fs_tools.py` and demonstrate reading a PDF resume | "The read tool extracts text and metadata from PDF, TXT, and DOCX files." |
| 0:40–1:00 | Ask the assistant to list PDF resumes | "The LLM interprets the request and selects the list-files function with the appropriate extension filter." |
| 1:00–1:25 | Search for Python in a resume | "The search function performs case-insensitive keyword matching and returns relevant context." |
| 1:25–1:55 | Ask the assistant to summarize `resume_06.pdf` and save the result | "The assistant reads the resume, generates a factual summary, and uses the write function to save the output." |
| 1:55–2:20 | Show the generated output and test results | "The generated summary is saved locally. The automated test suite also validates the file operations, with all eight tests passing." |

### Before recording

- Activate the virtual environment.
- Verify that `.env` contains valid API configuration.
- Run `pytest -v` and confirm the tests pass.
- Run `python main.py` and verify a successful LLM request.
- Keep the terminal font large enough to read.
- Do not show API keys or other credentials in the recording.

## 14. Limitations and Future Improvements

### Current limitations

- PDF extraction uses text-layer extraction. Image-only or scanned PDFs require OCR, which is outside the current implementation.
- Automated tests focus on file-system functionality. End-to-end LLM tool selection requires a live API connection.
- The assistant operates within the configured project workspace rather than providing unrestricted access to the computer.

### Potential future improvements

- Add OCR support for scanned PDF documents.
- Add automated integration tests using mocked LLM responses.
- Support additional document formats.
- Improve handling of large files and long documents.
- Add a graphical user interface.

## 15. Conclusion

The LLM-Powered File System Assistant demonstrates how structured function calling can connect a large language model to controlled Python utilities.

The application supports reading, listing, searching, and writing files through natural-language instructions. It demonstrates sequential tool execution, document extraction, resume analysis, error handling, and workspace-level security.

The implementation separates LLM orchestration from file-system operations and includes automated tests to validate the core functionality.