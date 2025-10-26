# AIDA Desktop Assistant Suite - Troubleshooting Guide & FAQ

## Table of Contents
1. [Common Issues and Solutions](#common-issues-and-solutions)
2. [Installation Problems](#installation-problems)
3. [Agent-Specific Issues](#agent-specific-issues)
4. [Performance Issues](#performance-issues)
5. [Configuration Problems](#configuration-problems)
6. [Frequently Asked Questions](#frequently-asked-questions)
7. [Error Messages Reference](#error-messages-reference)
8. [Getting Help](#getting-help)

## Common Issues and Solutions

### AIDA Won't Start

**Symptoms:**
- Application fails to launch
- Error messages during startup
- Blank or frozen window

**Solutions:**

1. **Check System Requirements**
   ```bash
   python --version  # Should be 3.8+
   ```
   - Ensure Python 3.8 or higher is installed
   - Verify sufficient disk space (500MB minimum)
   - Check available RAM (4GB recommended)

2. **Verify Installation**
   ```bash
   # Check if AIDA is properly installed
   python -c "import aida; print('AIDA installed successfully')"
   ```

3. **Run with Debug Mode**
   ```bash
   python main.py --debug
   ```
   - Check console output for specific error messages
   - Look for missing dependencies or permission issues

4. **Reset Configuration**
   ```bash
   # Backup and reset configuration
   mv ~/.aida ~/.aida.backup
   python main.py
   ```

5. **Check File Permissions**
   - Ensure AIDA has read/write access to its data directory
   - On Linux/macOS: `chmod -R 755 ~/.aida`
   - On Windows: Check folder properties and security settings

### GUI Issues

**Problem: Interface appears corrupted or elements are missing**

**Solutions:**
1. **Update Display Drivers**
   - Ensure graphics drivers are up to date
   - Try running with software rendering: `python main.py --software-render`

2. **Check Display Scaling**
   - High DPI displays may cause scaling issues
   - Try adjusting system display scaling settings
   - Use: `python main.py --scale-factor=1.0`

3. **Font Issues**
   - Install required system fonts
   - Reset font cache on Windows: `fc-cache -f -v`

**Problem: Application freezes or becomes unresponsive**

**Solutions:**
1. **Check System Resources**
   - Monitor CPU and memory usage
   - Close other resource-intensive applications
   - Restart AIDA if memory usage exceeds 1GB

2. **Disable Problematic Features**
   - Temporarily disable auto-cleanup
   - Reduce batch processing sizes
   - Turn off real-time file monitoring

## Installation Problems

### Python Dependencies

**Problem: Import errors or missing modules**

```
ModuleNotFoundError: No module named 'sklearn'
```

**Solutions:**
1. **Reinstall Dependencies**
   ```bash
   pip install --upgrade -r requirements.txt
   ```

2. **Use Virtual Environment**
   ```bash
   python -m venv aida_env
   source aida_env/bin/activate  # Linux/macOS
   # or
   aida_env\Scripts\activate     # Windows
   pip install -r requirements.txt
   ```

3. **Check Python Path**
   ```bash
   python -c "import sys; print(sys.path)"
   ```

### Platform-Specific Issues

**Windows:**
- **Error:** "MSVCP140.dll is missing"
  - **Solution:** Install Microsoft Visual C++ Redistributable
  - Download from Microsoft's official website

- **Error:** Permission denied errors
  - **Solution:** Run as Administrator or adjust UAC settings
  - Check Windows Defender exclusions

**macOS:**
- **Error:** "AIDA.app is damaged and can't be opened"
  - **Solution:** `xattr -cr /Applications/AIDA.app`
  - Allow app in System Preferences > Security & Privacy

- **Error:** Gatekeeper blocking execution
  - **Solution:** Right-click app and select "Open"
  - Or disable Gatekeeper temporarily: `sudo spctl --master-disable`

**Linux:**
- **Error:** Missing system libraries
  - **Solution:** Install required packages:
    ```bash
    # Ubuntu/Debian
    sudo apt-get install python3-tk python3-dev
    
    # CentOS/RHEL
    sudo yum install tkinter python3-devel
    ```

- **Error:** AppImage won't execute
  - **Solution:** Make executable: `chmod +x AIDA.AppImage`
  - Install FUSE: `sudo apt-get install fuse`

## Agent-Specific Issues

### Desktop Automation Agent

**Problem: File organization fails**

**Error Messages:**
- "Permission denied"
- "File not found"
- "Insufficient disk space"

**Solutions:**

1. **Check Permissions**
   ```bash
   # Test directory access
   ls -la /path/to/source/directory
   touch /path/to/target/directory/test_file
   ```

2. **Verify Paths**
   - Ensure source and target directories exist
   - Check for special characters in file names
   - Verify network drive accessibility

3. **Disk Space Issues**
   ```bash
   df -h  # Check available space
   ```
   - Free up space before organizing
   - Use move instead of copy operations

4. **Handle Large Files**
   - Increase timeout settings in configuration
   - Process files in smaller batches
   - Exclude very large files temporarily

**Problem: System cleanup removes important files**

**Prevention:**
1. **Use Dry Run Mode**
   ```python
   result = agent.execute_task("cleanup_system", {
       "dry_run": True,  # Preview only
       "temp_directories": ["/tmp"]
   })
   ```

2. **Configure Exclusions**
   ```yaml
   # In config/aida_config.yaml
   desktop_agent:
     cleanup_exclusions:
       - "*.log"
       - "important_*"
       - "/tmp/keep_this_folder/*"
   ```

3. **Set Conservative Age Limits**
   - Use longer age thresholds (30+ days)
   - Start with small file size limits

### Knowledge Base Agent

**Problem: Search returns no results**

**Symptoms:**
- Empty search results for known questions
- Database appears empty
- Slow query performance

**Solutions:**

1. **Check Database Integrity**
   ```bash
   sqlite3 data/knowledge.db ".schema"
   sqlite3 data/knowledge.db "SELECT COUNT(*) FROM knowledge_entries;"
   ```

2. **Rebuild Search Index**
   ```python
   from aida.services.database import DatabaseService
   db = DatabaseService()
   db.rebuild_search_index()
   ```

3. **Adjust Search Sensitivity**
   ```yaml
   # In configuration
   knowledge_agent:
     search_sensitivity: 0.5  # Lower = more permissive
   ```

4. **Import Sample Data**
   ```python
   # Add test entries to verify functionality
   agent.execute_task("add_knowledge_entry", {
       "question": "Test question",
       "answer": "Test answer",
       "category": "test"
   })
   ```

**Problem: Database corruption**

**Error Messages:**
- "Database is locked"
- "Database disk image is malformed"

**Solutions:**

1. **Backup and Repair**
   ```bash
   # Backup current database
   cp data/knowledge.db data/knowledge.db.backup
   
   # Attempt repair
   sqlite3 data/knowledge.db ".recover" | sqlite3 data/knowledge_recovered.db
   ```

2. **Reset Database**
   ```bash
   # Last resort - creates new empty database
   rm data/knowledge.db
   python main.py  # Will create new database
   ```

### Email Sorting Agent

**Problem: Low classification accuracy**

**Symptoms:**
- Emails consistently misclassified
- Low confidence scores
- Poor category distribution

**Solutions:**

1. **Improve Training Data**
   - Ensure balanced examples across categories
   - Add more diverse training samples
   - Remove mislabeled training data

2. **Retrain Model**
   ```python
   # Collect more training data
   training_data = load_labeled_emails("improved_training_set.json")
   
   result = agent.execute_task("train_model", {
       "training_data": training_data,
       "validation_split": 0.2
   })
   
   print(f"New accuracy: {result.accuracy:.2f}")
   ```

3. **Adjust Classification Threshold**
   ```yaml
   email_agent:
     confidence_threshold: 0.6  # Lower threshold
   ```

4. **Feature Engineering**
   - Add custom keywords for specific categories
   - Include sender domain analysis
   - Consider email metadata (time, size, etc.)

**Problem: Email parsing errors**

**Error Messages:**
- "Invalid email format"
- "Encoding error"
- "Malformed email data"

**Solutions:**

1. **Check Email Format**
   ```python
   # Validate email file format
   import json
   with open("emails.json", "r") as f:
       data = json.load(f)
       print(f"Loaded {len(data)} emails")
   ```

2. **Handle Encoding Issues**
   ```python
   # Try different encodings
   encodings = ['utf-8', 'latin-1', 'cp1252']
   for encoding in encodings:
       try:
           with open("emails.json", "r", encoding=encoding) as f:
               data = json.load(f)
           break
       except UnicodeDecodeError:
           continue
   ```

3. **Preprocess Email Data**
   - Remove or escape special characters
   - Validate required fields (subject, sender, content)
   - Handle missing or null values

## Performance Issues

### Slow File Operations

**Symptoms:**
- File organization takes excessive time
- System becomes unresponsive during operations
- High CPU or disk usage

**Solutions:**

1. **Optimize Batch Sizes**
   ```yaml
   desktop_agent:
     batch_size: 100  # Process files in smaller batches
     parallel_processing: false  # Disable if causing issues
   ```

2. **Exclude Large Files**
   ```yaml
   desktop_agent:
     max_file_size_mb: 100  # Skip files larger than 100MB
   ```

3. **Use SSD Storage**
   - Move AIDA data directory to SSD
   - Ensure target directories are on fast storage

4. **Monitor System Resources**
   ```bash
   # Linux/macOS
   top -p $(pgrep -f "python.*main.py")
   
   # Windows
   tasklist /fi "imagename eq python.exe"
   ```

### Memory Usage Issues

**Problem: AIDA consumes excessive memory**

**Solutions:**

1. **Reduce Cache Sizes**
   ```yaml
   system:
     max_cache_size_mb: 50
     enable_result_caching: false
   ```

2. **Process Data in Chunks**
   - Limit email batch sizes
   - Process large directories incrementally
   - Clear results after processing

3. **Monitor Memory Usage**
   ```python
   import psutil
   import os
   
   process = psutil.Process(os.getpid())
   memory_mb = process.memory_info().rss / 1024 / 1024
   print(f"Memory usage: {memory_mb:.1f} MB")
   ```

### Database Performance

**Problem: Slow knowledge base queries**

**Solutions:**

1. **Optimize Database**
   ```sql
   -- Run in SQLite
   VACUUM;
   ANALYZE;
   REINDEX;
   ```

2. **Add Indexes**
   ```sql
   CREATE INDEX IF NOT EXISTS idx_keywords_fts ON knowledge_entries(keywords);
   CREATE INDEX IF NOT EXISTS idx_category_question ON knowledge_entries(category, question);
   ```

3. **Limit Result Sets**
   ```yaml
   knowledge_agent:
     max_results_per_query: 5
     enable_pagination: true
   ```

## Configuration Problems

### Invalid Configuration Files

**Problem: Configuration errors prevent startup**

**Error Messages:**
- "Invalid configuration format"
- "Missing required configuration key"
- "Configuration validation failed"

**Solutions:**

1. **Validate YAML Syntax**
   ```bash
   python -c "import yaml; yaml.safe_load(open('config/aida_config.yaml'))"
   ```

2. **Reset to Defaults**
   ```bash
   # Backup current config
   cp config/aida_config.yaml config/aida_config.yaml.backup
   
   # Copy default configuration
   cp config/aida_config.yaml.default config/aida_config.yaml
   ```

3. **Check Required Fields**
   ```yaml
   # Minimum required configuration
   system:
     log_level: "INFO"
     data_directory: "~/.aida"
   
   agents:
     desktop_agent:
       enabled: true
     knowledge_agent:
       enabled: true
     email_agent:
       enabled: true
   ```

### Path Configuration Issues

**Problem: Invalid or inaccessible paths**

**Solutions:**

1. **Use Absolute Paths**
   ```yaml
   desktop_agent:
     default_organization_path: "/home/user/Organized"  # Not "~/Organized"
   ```

2. **Verify Path Existence**
   ```bash
   # Test path accessibility
   ls -la /path/to/directory
   touch /path/to/directory/test_write
   ```

3. **Handle Cross-Platform Paths**
   ```python
   from pathlib import Path
   
   # Use pathlib for cross-platform compatibility
   config_path = Path.home() / ".aida" / "config"
   ```

## Frequently Asked Questions

### General Questions

**Q: Is AIDA completely offline?**
A: Yes, AIDA operates entirely offline. No internet connection is required for any functionality. All processing happens locally on your machine.

**Q: What file formats does AIDA support?**
A: AIDA supports a wide range of file formats:
- Images: JPG, PNG, GIF, SVG, BMP, WebP
- Documents: PDF, DOC, DOCX, TXT, PPT, XLS
- Audio: MP3, WAV, M4A, FLAC, AAC
- Video: MP4, AVI, MKV, MOV, WMV
- Code: PY, CPP, JAVA, HTML, CSS, JS
- Archives: ZIP, RAR, 7Z, TAR, GZ

**Q: Can I add custom file categories?**
A: Yes, you can add custom file categories by modifying the configuration:
```yaml
desktop_agent:
  file_extensions_override:
    "CAD_Files": [".dwg", ".dxf", ".step"]
    "Scientific": [".csv", ".hdf5", ".nc"]
```

**Q: How much disk space does AIDA require?**
A: AIDA requires approximately 500MB for installation. Additional space is needed for:
- Knowledge database (typically 10-100MB)
- Email classification models (50-200MB)
- Log files and temporary data (varies)

**Q: Can I run multiple instances of AIDA?**
A: No, AIDA uses file locks to prevent multiple instances from conflicting. Only one instance can run at a time per user account.

### Security and Privacy

**Q: Is my data secure with AIDA?**
A: Yes, AIDA processes all data locally. No information is sent to external servers. Your files, knowledge base, and emails remain on your computer.

**Q: Does AIDA collect any usage data?**
A: No, AIDA does not collect or transmit any usage data, analytics, or telemetry. All operations are performed locally.

**Q: Can I encrypt my AIDA data?**
A: While AIDA doesn't provide built-in encryption, you can:
- Store AIDA data on an encrypted drive
- Use file system encryption (BitLocker, FileVault, LUKS)
- Implement custom encryption through the plugin system

### Customization and Extensions

**Q: Can I create custom agents?**
A: Yes, AIDA supports custom agents through its plugin architecture. See the Developer Guide for detailed instructions on creating custom agents.

**Q: How do I backup my AIDA data?**
A: Backup these directories:
- `~/.aida/` (configuration and data)
- `data/knowledge.db` (knowledge base)
- `data/models/` (trained models)

**Q: Can I import existing knowledge bases?**
A: Yes, you can import knowledge from:
- Markdown files
- CSV files with question/answer columns
- JSON files with structured Q&A data
- Other SQLite databases

**Q: How do I update AIDA?**
A: AIDA includes an auto-updater that checks for updates. You can also:
- Download new versions manually
- Use package managers if available
- Build from source for latest features

### Performance and Limits

**Q: What are AIDA's performance limits?**
A: Typical performance limits:
- File organization: 10,000+ files in 30 seconds
- Knowledge queries: Sub-2-second response for 10,000+ entries
- Email classification: 100+ emails in 10 seconds
- Memory usage: Under 500MB during normal operation

**Q: How can I improve AIDA's performance?**
A: Performance optimization tips:
- Use SSD storage for AIDA data
- Increase available RAM
- Process files in smaller batches
- Disable unnecessary features
- Regular database maintenance

**Q: Can AIDA handle very large files?**
A: AIDA can handle large files, but performance may be affected:
- Default limit: 1GB per file
- Configurable in settings
- Large files are processed sequentially
- Consider excluding very large files from batch operations

## Error Messages Reference

### Common Error Codes

| Error Code | Description | Solution |
|------------|-------------|----------|
| `AIDA_001` | Configuration file not found | Create default configuration |
| `AIDA_002` | Database connection failed | Check database file permissions |
| `AIDA_003` | Insufficient disk space | Free up disk space |
| `AIDA_004` | Permission denied | Run with appropriate permissions |
| `AIDA_005` | Invalid file format | Check file format and encoding |
| `AIDA_006` | Model loading failed | Retrain or restore model |
| `AIDA_007` | Network path not accessible | Check network connectivity |
| `AIDA_008` | Memory allocation failed | Reduce batch sizes or restart |

### Detailed Error Solutions

**Error: "Agent initialization failed"**
- Check agent configuration
- Verify required dependencies
- Review log files for specific errors
- Try disabling problematic agents

**Error: "File operation timeout"**
- Increase timeout settings
- Check file system performance
- Reduce batch sizes
- Verify file accessibility

**Error: "Model training failed"**
- Check training data format
- Ensure sufficient training examples
- Verify data quality and labels
- Try different model parameters

## Getting Help

### Log Files

AIDA creates detailed log files to help diagnose issues:

**Log Locations:**
- Windows: `%USERPROFILE%\.aida\logs\`
- macOS: `~/Library/Logs/AIDA/`
- Linux: `~/.aida/logs/`

**Log Levels:**
- `DEBUG`: Detailed debugging information
- `INFO`: General operational messages
- `WARNING`: Potential issues
- `ERROR`: Error conditions
- `CRITICAL`: Serious errors requiring attention

**Enable Debug Logging:**
```yaml
system:
  log_level: "DEBUG"
  enable_file_logging: true
```

### Diagnostic Information

When reporting issues, include:

1. **System Information**
   ```bash
   python --version
   uname -a  # Linux/macOS
   systeminfo  # Windows
   ```

2. **AIDA Version**
   ```python
   python -c "import aida; print(aida.__version__)"
   ```

3. **Configuration**
   - Sanitized configuration file (remove sensitive paths)
   - Enabled agents and features

4. **Error Details**
   - Complete error messages
   - Steps to reproduce
   - Expected vs actual behavior

### Support Channels

1. **Documentation**: Check User Manual and Developer Guide
2. **Issue Tracker**: Report bugs and feature requests
3. **Community Forum**: Ask questions and share solutions
4. **Email Support**: For critical issues or security concerns

### Self-Help Checklist

Before seeking help, try these steps:

- [ ] Check system requirements
- [ ] Verify installation integrity
- [ ] Review configuration files
- [ ] Check log files for errors
- [ ] Try with default configuration
- [ ] Test with minimal data set
- [ ] Restart AIDA and system
- [ ] Check for known issues in documentation

This troubleshooting guide covers the most common issues encountered with AIDA. For additional help, consult the other documentation files or contact support through the appropriate channels.