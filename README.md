# ReceiptSort Sample Application

A Tkinter desktop application demonstrating the **ReceiptSort Python library**. It allows users to select receipt files, extract financial information using AI, view the extracted results, and export the data to Excel.

This repository serves as a sample application to demonstrate the functionality of the ReceiptSort library.

## 1. Features

- **Receipt Selection:** Select individual receipt files from your computer.
- **ZIP Extraction:** Select a ZIP archive containing multiple supported documents.
- **AI-Powered Extraction:** Extract financial information from receipts using the ReceiptSort library and Google Gemini.
- **Results Display:** View extracted information in a table.
- **Excel Export:** Export processed receipt information into an Excel workbook.
- **Custom API Key:** Enter your Gemini API key through the application.

## 2. Supported File Formats

The application supports the following input formats:

- JPEG / JPG
- PNG
- PDF
- CSV
- XLSX
- ZIP archives containing supported files

## 3. Requirements

- Python 3.10 or newer
- Google Gemini API key
- Internet connection for AI-powered processing

## 4. Installation

### Step 1: Clone the repository

```bash
git clone https://github.com/amierashraf006/ossTeam10-sampleApplication.git
cd ossTeam10-sampleApplication
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

Activate the environment:

**Windows:**
```powershell
.venv\Scripts\activate
```

**macOS / Linux:**
```bash
source .venv/bin/activate
```

### Step 3: Install dependencies

```bash
python -m pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ -r requirements.txt
```

This installs the ReceiptSort library and the application's required dependencies.

## 5. Gemini API Key Setup

The application uses Google Gemini for AI-powered document processing.

1. Obtain a Gemini API key from [Google AI Studio](https://aistudio.google.com/).
2. Open the ReceiptSort application.
3. Enter your API key in the **Gemini API key** field.
4. Select your receipt files and start processing.

Your API key is entered directly into the application and is not intended to be committed to this repository.

**Important:** Never upload or share your actual API key.

## 6. Running the Application

After installing the dependencies, run:

```bash
python -m src.app
```

The application window will open.

### Basic Workflow

1. Enter your Gemini API key.
2. Select individual receipt files or a ZIP archive.
3. Click **Process with AI**.
4. Review the extracted financial information.
5. Click **Export to Excel** to save the results.

## 7. Sample Data

The `sample_data/` directory is intended to contain example receipt images and documents for testing and demonstration.

Users can also select their own supported receipt files or ZIP archives.

## 8. ReceiptSort Library

This application uses the ReceiptSort Python library for document extraction, AI-powered parsing, and Excel export.

Library repository:

[ReceiptSort Python Library](https://github.com/amierashraf006/ossTeam10-pythonLibrary)

## 9. Project Status

This repository is an initial project skeleton.

The project structure, application interface, dependencies, and supporting resources are being organized. Some components may be incomplete and will be improved in future updates.

## 10. License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
