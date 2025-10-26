# AIDA Desktop Assistant Suite - User Manual

## Table of Contents
1. [Introduction](#introduction)
2. [Installation](#installation)
3. [Getting Started](#getting-started)
4. [Desktop Automation Agent](#desktop-automation-agent)
5. [Knowledge Base Agent](#knowledge-base-agent)
6. [Email Sorting Agent](#email-sorting-agent)
7. [Settings and Configuration](#settings-and-configuration)
8. [Tips and Best Practices](#tips-and-best-practices)

## Introduction

Welcome to AIDA (AI Desktop Assistant Suite), your comprehensive offline AI automation system. AIDA helps you manage files, access local knowledge, and organize emails without requiring an internet connection.

### Key Features
- **Desktop Automation**: Intelligent file organization and system cleanup
- **Knowledge Base**: Local question-answering system with fuzzy search
- **Email Sorting**: Machine learning-powered email classification
- **Cross-Platform**: Works on Windows, macOS, and Linux
- **Offline Operation**: No internet connection required

## Installation

### System Requirements
- Python 3.8 or higher
- 500MB available disk space
- 4GB RAM (recommended)
- Supported OS: Windows 10+, macOS 10.14+, Ubuntu 18.04+

### Installation Steps

1. **Download AIDA**
   - Download the appropriate installer for your operating system
   - Windows: `AIDA-Setup.exe`
   - macOS: `AIDA.dmg`
   - Linux: `AIDA.AppImage`

2. **Install AIDA**
   - **Windows**: Run the installer and follow the setup wizard
   - **macOS**: Drag AIDA to your Applications folder
   - **Linux**: Make the AppImage executable and run it

3. **First Launch**
   - Launch AIDA from your applications menu
   - The application will create necessary configuration files
   - You'll see the main Control Panel interface

## Getting Started

### Main Interface Overview

When you launch AIDA, you'll see the Control Panel with three main tabs:

```
┌─────────────────────────────────────────────────┐
│ AIDA Desktop Assistant Suite                    │
├─────────────────────────────────────────────────┤
│ [Desktop] [Knowledge] [Email] [Settings]        │
├─────────────────────────────────────────────────┤
│                                                 │
│           Tab Content Area                      │
│                                                 │
├─────────────────────────────────────────────────┤
│ Status: Ready | Last Action: None               │
└─────────────────────────────────────────────────┘
```

### Navigation
- Click on tabs to switch between different agents
- The status bar shows current operations and system status
- Use the Settings tab to configure agent behavior

## Desktop Automation Agent

The Desktop Automation Agent helps organize files and clean up your system.

### File Organization

1. **Select Source Directory**
   - Click "Browse" next to "Source Directory"
   - Choose the folder you want to organize (e.g., Downloads)

2. **Choose Target Directory**
   - Click "Browse" next to "Target Directory"
   - Select where organized files should be placed

3. **Start Organization**
   - Click "Organize Files"
   - Watch the progress bar as files are categorized
   - View results in the status area

#### File Categories
AIDA automatically sorts files into these categories:
- **Images**: .jpg, .png, .gif, .svg, .bmp, .webp
- **Documents**: .pdf, .doc, .docx, .txt, .ppt, .xls
- **Audio**: .mp3, .wav, .m4a, .flac, .aac
- **Videos**: .mp4, .avi, .mkv, .mov, .wmv
- **Code**: .py, .cpp, .java, .html, .css, .js
- **Archives**: .zip, .rar, .7z, .tar, .gz

### System Cleanup

1. **Select Cleanup Options**
   - Check "Temporary Files" to clean system temp directories
   - Check "Cache Files" to clean application caches
   - Set age threshold (files older than X days)

2. **Preview Cleanup**
   - Click "Preview Cleanup" to see what will be deleted
   - Review the list of files and total space to be freed

3. **Execute Cleanup**
   - Click "Start Cleanup" to remove selected files
   - Monitor progress and view cleanup summary

### Usage Example

**Organizing Downloads Folder:**
1. Navigate to Desktop tab
2. Source Directory: `/Users/john/Downloads`
3. Target Directory: `/Users/john/Organized`
4. Click "Organize Files"
5. Result: Files sorted into `Organized/Images/`, `Organized/Documents/`, etc.

## Knowledge Base Agent

The Knowledge Base Agent provides instant answers from your local knowledge database.

### Searching Knowledge

1. **Enter Your Question**
   - Type your question in the search box
   - Use natural language (e.g., "How do I reset my password?")

2. **View Results**
   - Relevant answers appear below with confidence scores
   - Multiple related answers may be shown
   - Click on answers to view full details

3. **Refine Search**
   - Try different keywords if no results found
   - Use broader terms for better matching

### Managing Knowledge Entries

1. **Add New Knowledge**
   - Click "Add Entry" button
   - Enter question and answer
   - Select appropriate category
   - Click "Save"

2. **Edit Existing Entries**
   - Search for the entry you want to modify
   - Click "Edit" next to the result
   - Make changes and save

3. **Delete Entries**
   - Find the entry to remove
   - Click "Delete" and confirm

### Usage Example

**Adding Company Policy Information:**
1. Navigate to Knowledge tab
2. Click "Add Entry"
3. Question: "What is the remote work policy?"
4. Answer: "Employees can work remotely up to 3 days per week..."
5. Category: "HR Policies"
6. Click "Save"

**Searching for Information:**
1. Type: "remote work"
2. View matching results with confidence scores
3. Click on most relevant answer for full details

## Email Sorting Agent

The Email Sorting Agent uses machine learning to categorize your emails automatically.

### Processing Emails

1. **Load Email Data**
   - Click "Load Emails" button
   - Select email files (JSON or EML format)
   - Or choose a directory containing email files

2. **Start Classification**
   - Click "Classify Emails"
   - Watch progress as emails are processed
   - View classification results in real-time

3. **Review Results**
   - See emails sorted by category
   - Check confidence scores for each classification
   - Export results to CSV or JSON

### Email Categories

AIDA classifies emails into these categories:
- **Work**: Professional communications, meetings, projects
- **Finance**: Banking, invoices, financial statements
- **Promotions**: Marketing emails, newsletters, ads
- **Personal**: Family, friends, personal correspondence
- **Spam**: Unwanted or suspicious emails

### Training the Model

1. **Prepare Training Data**
   - Collect sample emails for each category
   - Ensure balanced representation across categories

2. **Start Training**
   - Click "Train Model" in the Email tab
   - Select your labeled training data
   - Wait for training to complete

3. **Evaluate Performance**
   - Review accuracy metrics
   - Test with sample emails
   - Retrain if accuracy is below 80%

### Usage Example

**Processing Outlook Export:**
1. Export emails from Outlook as JSON
2. Navigate to Email tab in AIDA
3. Click "Load Emails" and select the JSON file
4. Click "Classify Emails"
5. Review results: 45 Work, 23 Personal, 12 Promotions, 8 Finance
6. Export results for further processing

## Settings and Configuration

### Accessing Settings

Click the "Settings" tab or use the menu: `File > Settings`

### Desktop Agent Settings

- **Default Organization Path**: Where organized files are placed
- **File Extension Overrides**: Custom category mappings
- **Auto-organize Downloads**: Automatically organize new downloads
- **Cleanup Schedule**: Automatic cleanup frequency

### Knowledge Base Settings

- **Database Location**: Path to SQLite knowledge database
- **Search Sensitivity**: Fuzzy matching threshold
- **Result Limit**: Maximum results per query
- **Auto-backup**: Automatic database backup settings

### Email Agent Settings

- **Model Path**: Location of trained classification model
- **Confidence Threshold**: Minimum confidence for classification
- **Training Data Path**: Default location for training data
- **Result Export Format**: Default export format (CSV/JSON)

### General Settings

- **Log Level**: Verbosity of application logging
- **Theme**: Light or dark interface theme
- **Auto-update**: Automatic update checking
- **Language**: Interface language (if multiple supported)

## Tips and Best Practices

### File Organization
- Regularly organize your Downloads folder to prevent clutter
- Create custom file extension mappings for specialized file types
- Use descriptive folder names for better organization
- Set up automatic cleanup schedules for maintenance

### Knowledge Management
- Use clear, specific questions when adding knowledge entries
- Include relevant keywords in answers for better searchability
- Organize entries into logical categories
- Regularly backup your knowledge database

### Email Classification
- Provide diverse training examples for better accuracy
- Review and correct misclassifications to improve the model
- Retrain the model periodically with new data
- Use confidence scores to identify uncertain classifications

### Performance Optimization
- Close unused tabs to save memory
- Limit file organization to reasonable batch sizes (< 10,000 files)
- Keep knowledge database under 100MB for optimal performance
- Regular system cleanup helps maintain performance

### Troubleshooting Common Issues

**AIDA won't start:**
- Check system requirements
- Verify Python installation
- Run as administrator (Windows) or with sudo (Linux)

**File organization fails:**
- Check source/target directory permissions
- Ensure sufficient disk space
- Verify paths are accessible

**Knowledge search returns no results:**
- Try broader search terms
- Check database integrity
- Verify knowledge entries exist

**Email classification is inaccurate:**
- Retrain model with more diverse data
- Check training data quality
- Adjust confidence threshold

For additional support, see the Troubleshooting Guide or FAQ section.